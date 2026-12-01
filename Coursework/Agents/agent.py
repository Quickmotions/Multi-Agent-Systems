import heapq


class Agent:

    def __init__(self, id, speed, velocity, size, starting_pos):
        self.id = id
        self.destination_node_id: int = 0
        self.route: list[int] = []
        self.position = starting_pos # last interacted Node
        self.padding: float = size
        self.distance_along_route: int = 0
        self.has_reached_destination = False
        
        # movement
        self.has_entered_simulation = False
        self.max_speed: float = speed
        self.current_speed: float = 0
        self.future_speed: float = 0
        self.overtake_speed_min: float = 20
        self.velocity: float = velocity
        self.size: int = size
        
        # percepts and decisions
        self.make_move = False
        self.current_route = None
        self.vehicle_ahead_size: int = 0
        self.vehicle_ahead: bool = False
        self.vehicle_ahead_future_speed: float = 0
        self.vehicle_ahead_distance_along_route: float = 0
        self.vehicle_ahead_id: int = 0
        
        # logging
        self.time_spent_moving: int = 0
        self.time_spent_waiting: int = 0
        self.average_speed: list[float] = []

    def info(self) -> str:
        return f"Agent: {self.id} - Node: {self.position} @ {self.distance_along_route}m, travelling at {self.current_speed}m/t"
    
    def calculate_route(self, current_node_id, nodes):
        # Dijkstra's Algorithm pathfinding
        self.route = []
        node_by_id = {node.id: node for node in nodes}
        if current_node_id not in node_by_id:
            raise ValueError(f"Unknown starting node: {current_node_id}")
        if self.destination_node_id not in node_by_id:
            raise ValueError(f"Unknown destination node: {self.destination_node_id}")

        distances = {current_node_id: 0}
        previous = {}
        pending = [(0, current_node_id)]
        while pending:
            distance, node_id = heapq.heappop(pending)
            if distance != distances[node_id]:
                continue
            if node_id == self.destination_node_id:
                break

            for route in node_by_id[node_id].routes:
                if route.destination_id not in node_by_id:
                    raise ValueError(f"Unknown node on route: {route.destination_id}")
                new_distance = distance + route.length
                if new_distance < distances.get(route.destination_id, float("inf")):
                    distances[route.destination_id] = new_distance
                    previous[route.destination_id] = node_id
                    heapq.heappush(pending, (new_distance, route.destination_id))

        if self.destination_node_id not in distances:
            return

        node_id = self.destination_node_id
        while node_id != current_node_id:
            self.route.append(node_id)
            node_id = previous[node_id]
        self.route.reverse()

    def set_destination(self, destination_id, mas):
        self.destination_node_id = destination_id
        self.calculate_route(self.position, mas.nodes)

    def get_next_action(self) -> int:
        if len(self.route) < 1:
            return None
        return self.route[0]

    def node_reached(self, origin_node, destination_node, tick):
        self.distance_along_route = 0
        origin_node.remove_vehicle_from_route(self.route[0], self)
        if destination_node: 
            destination_node.add_vehicle_to_route(self.route[1], self, tick)
        self.position = self.route[0]
        self.route.pop(0)


    def increase_speed(self):
            self.current_speed += self.velocity
            if self.current_speed > self.max_speed:
                self.current_speed = self.max_speed

    def stop_speed(self):
        self.current_speed = 0
        self.future_speed = 0

    def can_overtake(self) -> bool:
        """Checks whether an overtake is possible and updates vehicle ordering."""

        # Find vehicles beyond the obstruction
        vehicles_ahead = [
            v for v in self.current_route.vehicles
            if v.distance_along_route > self.vehicle_ahead_distance_along_route
            and v.id != self.id
        ]

        next_vehicle = min(
            vehicles_ahead,
            key=lambda v: v.distance_along_route,
            default=None
        )

        # Calculate available space
        if next_vehicle:
            space_available = (
                next_vehicle.distance_along_route
                - next_vehicle.size
                - (self.vehicle_ahead_distance_along_route)
            )
        else:
            space_available = (
                self.current_route.length - self.vehicle_ahead_distance_along_route
            )

        space_required = self.size + (2 * self.padding)

        if space_available < space_required or self.current_speed < self.overtake_speed_min:
            return False

        print(f"Agent {self.id} overtook Agent {self.vehicle_ahead_id}")
        return True
            
            
    def move(self, debug: False):

        if not self.make_move: # agent decided not to move
            self.average_speed.append(self.current_speed)
            return
                    
        if debug and self.vehicle_ahead: print(f"Agent {self.id} - Moving on route {self.current_route.id} to position {self.distance_along_route}m at {self.current_speed}m/s. Next obstacle on route at {self.vehicle_ahead_distance_along_route-self.vehicle_ahead_size}m")
        if debug and not self.vehicle_ahead: print(f"Agent {self.id} - Moving on route {self.current_route.id} to position {self.distance_along_route}m at {self.current_speed}m/s. No obstacle, intersection at {self.current_route.length}m")
    

        # Determine the next obstruction
        if self.vehicle_ahead:
            next_obstruction_position = (
                self.vehicle_ahead_distance_along_route - self.vehicle_ahead_size
            )
            obstruction_speed = self.vehicle_ahead_future_speed
        else:
            next_obstruction_position = self.current_route.length
            obstruction_speed = 0

        # Calculate available movement
        distance_to_obstruction = (
            next_obstruction_position - self.distance_along_route
        )

        max_safe_speed = max(
            0,
            distance_to_obstruction - self.padding + obstruction_speed
        )

        # Attempt to overtake if normal acceleration would exceed safe speed
        self.increase_speed()

        if self.current_speed > max_safe_speed:

            if self.vehicle_ahead and not self.can_overtake():
                self.current_speed = max_safe_speed

        # Apply movement
        self.distance_along_route += self.current_speed
        self.average_speed.append(self.current_speed)


        # Estimate next-tick speed from the space that will remain after this move.
        next_speed = min(self.max_speed, self.current_speed + self.velocity)
        remaining_space = max(
            0,
            next_obstruction_position
            - self.distance_along_route
            - self.padding
            + obstruction_speed,
        )
        self.future_speed = min(next_speed, remaining_space)

    def decide(self, mas, tick, debug: bool):
        self.make_move = False
        self.time_spent_waiting += 1
        
        if self.has_reached_destination:
            return
        
        # 1. Check destination
        next_node = mas.get_intersection(id=self.get_next_action())

        # 2. Find current route
        current_node = mas.get_intersection(id=self.position)
        for route in mas.nodes[self.position].routes:
            if route.destination_id == next_node.id:
                current_route = route
                break
        else:
            raise ValueError(f"Vehicle {self.id} cannot find route on node {self.position} based on next route {next_node}")

        # 3. Spawn Vehicle
        if not self.has_entered_simulation:
            
            if not current_node.can_enter_route(self.route[0], self, tick):
                self.stop_speed()
                if debug: print(f"Agent {self.id} - No Space to spawn on route {self.route[0]}")
                return

            current_node.add_vehicle_to_route(self.route[0], self, tick)
            self.has_entered_simulation = True
            if debug: print(f"Agent {self.id} - Spawned onto route {current_route.id}")
            return

        # 4 Check end of current route
        if self.distance_along_route + self.padding >= current_route.length:
            
            # 4.1 Traffic light
            traffic_light = next_node.traffic_light
            if traffic_light and current_node.id in traffic_light.red_nodes:
                self.stop_speed()
                if debug: print(f"Agent {self.id} - Route {current_route.id} Reached a red light on node {next_node.id}")
                return
            
            # 4.2 Finished Route
            if len(self.route) == 1:
                self.has_reached_destination = True
                self.has_entered_simulation = False
                self.node_reached(current_node, None, tick)
                if debug: print(f"Agent {self.id} - Finished Route .")
                return 
            
            # 4.3 Space on next route
            if not next_node.can_enter_route(self.route[1], self, tick):
                self.stop_speed()
                if debug: print(f"Agent {self.id} - Route {self.route[1]} is full, stopping and waiting.")
                return

            # 4.4 Enter next node
            if debug: print(f"Agent {self.id} - Entering node {next_node.id}, Exiting node {current_node.id}")
            self.node_reached(current_node, next_node, tick)
            return

        # 5. Move along current route
        vehicle_ahead: Agent = current_node.get_next_obstruction_on_route(current_route.destination_id, self)
        self.current_route = current_route
        self.vehicle_ahead = False
        if vehicle_ahead:
            self.vehicle_ahead = True
            self.vehicle_ahead_distance_along_route = vehicle_ahead.distance_along_route
            self.vehicle_ahead_future_speed = vehicle_ahead.future_speed
            self.vehicle_ahead_size = vehicle_ahead.size
            self.vehicle_ahead_id = vehicle_ahead.id
        
        self.make_move = True
        self.time_spent_waiting -= 1
        self.time_spent_moving += 1
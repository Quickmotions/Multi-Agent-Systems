import heapq


class Agent:

    def __init__(self, id, speed, velocity, size, starting_pos):
        self.id = id
        self.max_speed: float = speed
        self.destination_node_id: int = 0
        self.size: int = size
        self.velocity: float = velocity
        self.current_speed: float = 0
        self.break_power: float = 20
        self.route: list[int] = []
        self.position = starting_pos # last interacted Node
        self.padding: float = size
        self.distance_along_route: int = 0
        self.has_reached_destination = False
        self.has_entered_simulation = False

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

    def node_reached(self, origin_node, destination_node):
        self.distance_along_route = 0
        origin_node.remove_vehicle_from_route(self.route[0], self)
        if destination_node: 
            destination_node.add_vehicle_to_route(self.route[1], self)
        self.position = self.route[0]
        self.route.pop(0)


    def increase_speed(self):
            self.current_speed += self.velocity
            if self.current_speed > self.max_speed:
                self.current_speed = self.max_speed

    def stop_speed(self):
        self.current_speed = 0

    def move_along_route(self, next_vehicle_position):

        if next_vehicle_position:
            distance_to_next_vehicle = next_vehicle_position - self.distance_along_route
            max_safe_speed = max(0, distance_to_next_vehicle - self.padding)

        if not next_vehicle_position:
            self.increase_speed()
        elif self.current_speed > max_safe_speed:
            self.current_speed = max_safe_speed
        else:
            self.increase_speed()
            self.current_speed = min(self.current_speed, max_safe_speed)

        self.distance_along_route += self.current_speed

    def update_movement(self, mas, debug: bool):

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
            
            if not current_node.can_enter_route(self.route[0], self):
                self.stop_speed()
                if debug: print(f"Agent {self.id} - No Space to spawn on route {self.route[0]}")
                return

            current_node.add_vehicle_to_route(self.route[0], self)
            self.has_entered_simulation = True
            if debug: print(f"Agent {self.id} - Spawned onto route {current_route.id}")
            return

        # 4. Check end of current route
        if self.distance_along_route + self.padding >= current_route.length:


            # Finished Route
            if len(self.route) == 1:
                self.has_reached_destination = True
                self.has_entered_simulation = False
                self.node_reached(current_node, None)
                if debug: print(f"Agent {self.id} - Finished Route .")
                return
            
            # Space on next route
            if not next_node.can_enter_route(self.route[1], self):
                self.stop_speed()
                if debug: print(f"Agent {self.id} - Route {self.route[1]} is full, stopping and waiting.")
                return
            
            # Traffic light
            traffic_light = next_node.traffic_light
            
            if traffic_light and current_node.id in traffic_light.red_nodes:
                self.stop_speed()
                if debug: print(f"Agent {self.id} - Route {current_route.id} Reached a red light on node {next_node.id}")
                return 

            # Enter next node
            if debug: print(f"Agent {self.id} - Entering node {next_node.id}, Exiting node {current_node.id}")
            self.node_reached(current_node, next_node)
            return

        # 5. Move along current route

        next_vehicle_position = current_node.get_next_obstruction_on_route(
            current_route.destination_id,
            self.id
            )
        self.move_along_route(next_vehicle_position)
        if debug: print(f"Agent {self.id} - Moving on route {current_route.id} to position {self.distance_along_route}m at {self.current_speed}m/s. Next obstacle on route at {next_vehicle_position}m")

    
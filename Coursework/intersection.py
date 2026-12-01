class Route:
    def __init__(self, id, length, direction, dest, origin):
        self.id: int = id
        self.destination_id: int = dest
        self.origin_id: int = origin
        self.length: int = length
        self.vehicles = []
        self.direction: int = direction
        self.space_left = length
        self.request_to_spawn: int = -1 # tick value

    def add_vehicle(self, vehicle, tick):
        self.vehicles.append(vehicle)
        self.space_left -= (vehicle.size + vehicle.padding)
        self.request_to_spawn = tick

    def remove_vehicle(self, vehicle):
        self.vehicles.remove(vehicle)
        self.space_left += (vehicle.size + vehicle.padding)

    
class Intersection:
    def __init__(self, number):
        self.id: int = number
        self.routes: list[Route] = []
        self.traffic_light = None

    def has_route(self, destination):
        for route in self.routes:
            if route.destination_id == destination:
                return True

    def add_route(self, route_id, direction, dest, length):
        new_route = Route(route_id, length, direction, dest, origin=self.id)
        self.routes.append(new_route)

    def add_traffic_light(self, traffic_light):
        self.traffic_light = traffic_light

    def update_traffic_light(self, tick):
        self.traffic_light.change_state(tick)

    def add_vehicle_to_route(self, route_id, vehicle, tick):
        
        for route in self.routes:
            if route.destination_id == route_id:
                route.add_vehicle(vehicle, tick)
                return
        else:
            raise ValueError(f"ADD VEHICLE ERROR: Unable to find route {route_id} on node {self.id} for vehicle {vehicle.id}")

    def remove_vehicle_from_route(self, route_id, vehicle):
        for route in self.routes:
            if route.destination_id == route_id:
                route.remove_vehicle(vehicle)
                return
        else:
            raise ValueError(f"REMOVE VEHICLE ERROR: Unable to find route {route_id} on node {self.id} for vehicle {vehicle.id}")


    def get_next_obstruction_on_route(self, route_id, vehicle_requested):
        """Returns the closest vehicle ahead of the requesting vehicle on the route."""

        for route in self.routes:
            if route.destination_id == route_id:

                requesting_vehicle_found = any(
                    vehicle.id == vehicle_requested.id for vehicle in route.vehicles
                )

                vehicle_in_front = None

                for vehicle in route.vehicles:

                    if vehicle.id == vehicle_requested.id:
                        continue

                    if requesting_vehicle_found:
                        if vehicle.distance_along_route <= vehicle_requested.distance_along_route:
                            continue

                    if (vehicle_in_front is None or
                        vehicle.distance_along_route < vehicle_in_front.distance_along_route):
                        vehicle_in_front = vehicle

                return vehicle_in_front

        raise ValueError(
            f"GET ROUTE SPACE ERROR: Unable to find route {route_id} on node {self.id}"
        )

    def can_enter_route(self, route_id, vehicle, tick) -> bool:
        """
        Checks whether a vehicle has sufficient space to enter a route.
        """
        for route in self.routes:
            if route.destination_id == route_id:
                break
        else:
            raise ValueError(f"ENTER ROUTE ERROR: Unable to find route {route_id} on node {self.id} for vehicle {vehicle.id}")

        if route.request_to_spawn == tick: # another vehicle spawned this tick
            return False

        # Empty route
        if len(route.vehicles) == 0:
            return True

        next_vehicle = self.get_next_obstruction_on_route(
            route_id, vehicle)

        required_space = vehicle.size + vehicle.padding
        space_on_route = route.length
        if next_vehicle:
            space_on_route = next_vehicle.distance_along_route - next_vehicle.size
        
        return space_on_route >= required_space
   
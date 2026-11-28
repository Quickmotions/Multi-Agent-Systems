class Route:
    def __init__(self, id, length, direction, dest, origin):
        self.id: int = id
        self.destination_id: int = dest
        self.origin_id: int = origin
        self.length: int = length
        self.vehicles = []
        self.direction: int = direction
        self.space_left = length

    def add_vehicle(self, vehicle):
        self.vehicles.append(vehicle)
        self.space_left -= (vehicle.size + vehicle.padding)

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

    def add_vehicle_to_route(self, route_id, vehicle):
        
        for route in self.routes:
            if route.destination_id == route_id:
                route.add_vehicle(vehicle)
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


    def get_next_obstruction_on_route(self, route_id, vehicle_requested_id) -> int:
        """returns next obstruction position ahead of vehicle on route_id and current speed of the obstruction"""
        for route in self.routes:
            if route.destination_id == route_id:

                vehicle_in_front = None
                for vehicle in route.vehicles:
                    if vehicle.id == vehicle_requested_id:
                        break # dont check vehicles behind requester
                    vehicle_in_front = vehicle
                
                if vehicle_in_front:
                    return vehicle_in_front.distance_along_route - vehicle_in_front.size
                return route.length # no vehicle ahead
        else:
            raise ValueError(f"GET ROUTE SPACE ERROR: : Unable to find route {route_id} on node {self.id}")

    def can_enter_route(self, route_id, vehicle) -> bool:
        """
        Checks whether a vehicle has sufficient space to enter a route.
        """
        for route in self.routes:
            if route.destination_id == route_id:
                break
        else:
            raise ValueError(f"ENTER ROUTE ERROR: Unable to find route {route_id} on node {self.id} for vehicle {vehicle.id}")

        # Empty route
        if not route.vehicles:
            return True

        next_vehicle_location = self.get_next_obstruction_on_route(
            route_id, vehicle.id)

        required_space = vehicle.size + vehicle.padding

        return next_vehicle_location >= required_space
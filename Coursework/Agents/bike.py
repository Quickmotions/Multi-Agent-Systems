from Agents.agent import Agent

class Bike(Agent):
    def __init__(self, id, speed, velocity, padding, overtake_speed_min, size, starting_pos):
        super().__init__(id, speed, velocity, padding, overtake_speed_min, size, starting_pos)
        
   
    def can_overtake(self, ahead_speed) -> bool:
        """Checks whether bike can overtake or filter past traffic."""

        # find next vehicle beyond overtakee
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
    
        # calculate available space
        if next_vehicle:
            space_available = (
                next_vehicle.distance_along_route
                - next_vehicle.size
                - self.vehicle_ahead_distance_along_route
            )
        else:
            space_available = (
                self.current_route.length - self.vehicle_ahead_distance_along_route
            )

        # Conventional car style overtaking
        can_overtake = (
            space_available >= self.size + (2 * self.padding)
        )


        # filtering through slow traffic
        filter_speed_threshold = 5  # m/s

        can_filter = (
            ahead_speed < filter_speed_threshold
        )
        # filter or overtake
        if self.current_speed > self.overtake_speed_min and (can_overtake or can_filter):
            return True

        return False
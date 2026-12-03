from Agents.agent import Agent

class Car(Agent):
    def __init__(self, id, speed, velocity, padding, overtake_speed_min, size, starting_pos):
        super().__init__(id, speed, velocity, padding, overtake_speed_min, size, starting_pos)
        
        
    def can_overtake(self, ahead_speed) -> bool:
        """Checks whether car can overtake."""

           # Find next vehicle beyond the obstruction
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
                - self.vehicle_ahead_distance_along_route
            )
        else:
            space_available = (
                self.current_route.length - self.vehicle_ahead_distance_along_route
            )

        # enough space accounting for vehicle in front accellerating
        space_required = self.size + (2 * self.padding)

        if space_available < space_required or self.current_speed < self.overtake_speed_min:
            return False
        return True
            
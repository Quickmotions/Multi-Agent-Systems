import matplotlib
matplotlib.use("TkAgg")  # Must be set before importing pyplot


import math
import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle


class NetworkVisualiser:

    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(12, 9))

        self.node_positions = {}

        # Visual settings
        self.lane_offset = 0.35
        self.node_radius = 0.7
        self.intersection_radius = 0.9

        self.animation = None

        self.vehicle_spacing = 0  # Visual separation between vehicles
        self.vehicle_size = 65       # Marker size


        # logging
        self.average_speeds = []
        self.time_spent_waiting = 0
        self.time_spent_moving = 0

    # --------------------------------------------------
    # NETWORK LAYOUT
    # --------------------------------------------------

    def calculate_node_positions(self, nodes):
        """
        Automatically arrange intersections in a circle.
        """

        count = len(nodes)

        if count == 0:
            return

        radius = max(5, count * 2.5)

        for i, node in enumerate(nodes):

            angle = (2 * math.pi * i / count) - math.pi / 2

            self.node_positions[node.id] = (
                radius * math.cos(angle),
                radius * math.sin(angle)
            )

    # --------------------------------------------------
    # ROUTE GEOMETRY
    # --------------------------------------------------

    def get_route_coordinates(self, start_id, end_id):
        """
        Calculate the coordinates for a directed route.

        Each route is offset to the left of its direction
        of travel, allowing vehicles to drive on the left.
        """

        x1, y1 = self.node_positions[start_id]
        x2, y2 = self.node_positions[end_id]

        dx = x2 - x1
        dy = y2 - y1

        distance = math.hypot(dx, dy)

        if distance == 0:
            return (x1, y1), (x2, y2)

        # Direction of travel
        direction_x = dx / distance
        direction_y = dy / distance

        # Perpendicular vector pointing left
        left_x = -direction_y
        left_y = direction_x

        # Offset into the left-hand lane
        offset_x = left_x * self.lane_offset
        offset_y = left_y * self.lane_offset

        # Move route away from intersection centres
        start = (
            x1 + direction_x * self.node_radius + offset_x,
            y1 + direction_y * self.node_radius + offset_y
        )

        end = (
            x2 - direction_x * self.node_radius + offset_x,
            y2 - direction_y * self.node_radius + offset_y
        )

        return start, end

    def interpolate_position(self, start, end, progress):
        """
        Find a position along a route using progress from 0 to 1.
        """

        x = start[0] + (end[0] - start[0]) * progress
        y = start[1] + (end[1] - start[1]) * progress

        return x, y

    # --------------------------------------------------
    # DRAW ROUTES
    # --------------------------------------------------

    def draw_routes(self, nodes):
        """
        Draw all directed routes between intersections.
        """

        for node in nodes:

            for route in node.routes:

                start, end = self.get_route_coordinates(
                    node.id,
                    route.destination_id
                )

                # Draw road and direction arrow
                self.ax.annotate(
                    "",
                    xy=end,
                    xytext=start,
                    arrowprops={
                        "arrowstyle": "-|>",
                        "color": "dimgray",
                        "linewidth": 4,
                        "mutation_scale": 14,
                        "shrinkA": 0,
                        "shrinkB": 0
                    },
                    zorder=1
                )

                # Route length
                midpoint = self.interpolate_position(
                    start, end, 0.5
                )

                self.ax.text(
                    midpoint[0],
                    midpoint[1] + 0.2,
                    f"{route.length}m",
                    fontsize=8,
                    ha="center",
                    color="black",
                    zorder=2
                )

    # --------------------------------------------------
    # DRAW TRAFFIC LIGHTS
    # --------------------------------------------------

    def draw_traffic_lights(self, nodes):
        """
        Draw traffic lights at the end of incoming routes.

        The traffic light belongs to the destination
        intersection and controls vehicles approaching it.
        """

        for node in nodes:

            for route in node.routes:

                destination = next(
                    (n for n in nodes if n.id == route.destination_id),
                    None
                )

                if destination is None:
                    continue

                traffic_light = destination.traffic_light

                if traffic_light is None:
                    continue

                start, end = self.get_route_coordinates(
                    node.id,
                    destination.id
                )

                # Determine light state using the incoming node ID
                if node.id in traffic_light.red_nodes:
                    colour = "red"

                elif node.id in traffic_light.green_nodes:
                    colour = "green"

                else:
                    colour = "grey"

                # Position light close to the destination intersection
                light_position = self.interpolate_position(
                    start, end, 0.97
                )

                self.ax.scatter(
                    light_position[0],
                    light_position[1],
                    s=100,
                    color=colour,
                    edgecolors="black",
                    linewidths=1,
                    zorder=5
                )

    # --------------------------------------------------
    # DRAW INTERSECTIONS
    # --------------------------------------------------

    def draw_nodes(self, nodes):

        for node in nodes:

            x, y = self.node_positions[node.id]

            # Intersection background
            circle = Circle(
                (x, y),
                radius=self.intersection_radius,
                facecolor="lightblue",
                edgecolor="black",
                linewidth=2,
                zorder=3
            )

            self.ax.add_patch(circle)

            # Node ID
            self.ax.text(
                x,
                y,
                str(node.id),
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                zorder=4
            )

    # --------------------------------------------------
    # DRAW VEHICLES
    # --------------------------------------------------

    def draw_vehicles(self, nodes):

        for node in nodes:
            for route in node.routes:

                start, end = self.get_route_coordinates(
                    node.id,
                    route.destination_id
                )

                # Sort vehicles by their position along the route
                sorted_vehicles = sorted(
                    route.vehicles,
                    key=lambda v: v.distance_along_route
                )

                for index, vehicle in enumerate(sorted_vehicles):

                    progress = vehicle.distance_along_route / route.length
                    progress = max(0, min(progress, 1))

                    # Convert visual spacing into route progress
                    spacing = self.vehicle_spacing / math.dist(start, end)

                    # Alternate small visual offsets to avoid clumping
                    progress -= index * spacing

                    progress = max(0, min(progress, 1))

                    x, y = self.interpolate_position(
                        start, end, progress
                    )

                    self.ax.scatter(
                        x,
                        y,
                        s=self.vehicle_size,
                        color="orange",
                        edgecolors="black",
                        zorder=6
                    )

                    self.ax.text(
                        x,
                        y + 0.35,
                        str(vehicle.id),
                        fontsize=8,
                        ha="center",
                        zorder=7
                    )
    # --------------------------------------------------
    # DRAW ENVIRONMENT
    # --------------------------------------------------

    def draw_environment(self, mas):

        self.ax.clear()

        nodes = mas.nodes

        self.ax.set_title(
            f"Traffic Simulation | Tick {mas.tick}",
            fontsize=14
        )

        self.ax.set_aspect("equal")
        self.ax.axis("off")

        # Draw in order so foreground objects appear correctly
        self.draw_routes(nodes)
        self.draw_traffic_lights(nodes)
        self.draw_nodes(nodes)
        self.draw_vehicles(nodes)

        # Keep visualisation centred around the network
        positions = list(self.node_positions.values())

        if positions:

            xs = [p[0] for p in positions]
            ys = [p[1] for p in positions]

            padding = 3

            self.ax.set_xlim(
                min(xs) - padding,
                max(xs) + padding
            )

            self.ax.set_ylim(
                min(ys) - padding,
                max(ys) + padding
            )

    # --------------------------------------------------
    # ANIMATION
    # --------------------------------------------------

    def animate(self, mas, vehicles, interval=500):
        
        self.calculate_node_positions(mas.nodes)

        def initialise():
            self.draw_environment(mas)

        def update(frame):
            # Advance simulation
            mas.update(vehicles, log=False)

            # Remove completed vehicles safely
            for vehicle in vehicles:
                if vehicle.has_reached_destination:
                    self.time_spent_waiting += vehicle.time_spent_waiting
                    self.time_spent_moving += vehicle.time_spent_moving
                    self.average_speeds.append(sum(vehicle.average_speed) / len(vehicle.average_speed))
                    vehicles.remove(vehicle)


            self.draw_environment(mas)

            if len(vehicles) == 0:
                print(f"Time Moving: {self.time_spent_moving}\nTime Stopped: {self.time_spent_waiting}\nAverage Speed: {sum(self.average_speeds) / len(self.average_speeds)}")
                return
        self.animation = FuncAnimation(
            self.fig,
            update,
            init_func=initialise,
            interval=interval,
            cache_frame_data=False,
            blit=False
        )

        plt.show()
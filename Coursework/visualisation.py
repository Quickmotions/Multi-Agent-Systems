import matplotlib
matplotlib.use("TkAgg")

import matplotlib.pyplot as plt
import math

from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle

from Agents.bike import Bike
from Agents.car import Car


class NetworkVisualiser:

    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(12, 9))

        self.node_positions = {}
        self.lane_offset = 0.55
        self.node_radius = 0.7
        self.intersection_radius = 0.7
        self.grid_scale = 10.0

        self.vehicle_spacing = 0
        self.vehicle_size = 65

        self.animation = None

        # vehicle statistics for graphs
        self.average_speeds = []
        self.time_spent_waiting = 0
        self.time_spent_moving = 0
        self.bike_average_speeds = []
        self.bike_count = 0
        self.bike_time_spent_waiting = 0
        self.bike_time_spent_moving = 0
        self.car_average_speeds = []
        self.car_count = 0
        self.car_time_spent_waiting = 0
        self.car_time_spent_moving = 0

    def record_vehicle_statistics(self, vehicle):
        """Collect statistical data from agent before deletion"""
        self.time_spent_waiting += vehicle.time_spent_waiting
        self.time_spent_moving += vehicle.time_spent_moving

        if isinstance(vehicle, Bike):
            average_speeds = self.bike_average_speeds
            self.bike_count += 1
            self.bike_time_spent_waiting += vehicle.time_spent_waiting
            self.bike_time_spent_moving += vehicle.time_spent_moving
        elif isinstance(vehicle, Car):
            average_speeds = self.car_average_speeds
            self.car_count += 1
            self.car_time_spent_waiting += vehicle.time_spent_waiting
            self.car_time_spent_moving += vehicle.time_spent_moving
        else:
            average_speeds = None

        if vehicle.average_speed:
            average_speed = sum(vehicle.average_speed) / len(vehicle.average_speed)
            self.average_speeds.append(average_speed)
            if average_speeds is not None:
                average_speeds.append(average_speed)

    def calculate_node_positions(self, nodes):
        """get intersection node coordinates for drawing"""
        self.node_positions.clear()
        for node in nodes:
            x, y = node.position
            self.node_positions[node.id] = (
                x * self.grid_scale,
                y * self.grid_scale,
            )

    # calculate route coordinates and offset the left lane
    def get_route_coordinates(self, start_id, end_id):
        x1, y1 = self.node_positions[start_id]
        x2, y2 = self.node_positions[end_id]

        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)

        if distance == 0:
            return (x1, y1), (x2, y2)

        direction_x = dx / distance
        direction_y = dy / distance

        offset_x = -direction_y * self.lane_offset
        offset_y = direction_x * self.lane_offset

        start = (
            x1 + direction_x * self.node_radius + offset_x,
            y1 + direction_y * self.node_radius + offset_y
        )

        end = (
            x2 - direction_x * self.node_radius + offset_x,
            y2 - direction_y * self.node_radius + offset_y
        )

        return start, end

    # Find a position along a route
    def interpolate_position(self, start, end, progress):
        return (
            start[0] + (end[0] - start[0]) * progress,
            start[1] + (end[1] - start[1]) * progress
        )

    def draw_routes(self, nodes):
        for node in nodes:
            for route in node.routes:

                start, end = self.get_route_coordinates(
                    node.id, route.destination_id
                )

                # adding direction arrows
                self.ax.annotate(
                    "",
                    xy=end,
                    xytext=start,
                    arrowprops={
                        "arrowstyle": "-|>",
                        "color": "dimgray",
                        "linewidth": 4,
                        "mutation_scale": 14
                    },
                    zorder=1
                )

                midpoint = self.interpolate_position(start, end, 0.5)

                self.ax.text(
                    midpoint[0],
                    midpoint[1] + 0.2,
                    f"{route.length}m",
                    fontsize=8,
                    ha="center",
                    zorder=2
                )

    def draw_traffic_lights(self, nodes):
        for node in nodes:
            for route in node.routes:

                destination = next(
                    (n for n in nodes if n.id == route.destination_id),
                    None
                )

                if destination is None or destination.traffic_light is None:
                    continue

                light = destination.traffic_light

                if node.id in light.red_nodes:
                    colour = "red"
                elif node.id in light.green_nodes:
                    colour = "green"
                else:
                    colour = "grey" # incorrectly set traffic light colour

                start, end = self.get_route_coordinates(
                    node.id, destination.id
                )

                x, y = self.interpolate_position(start, end, 0.97)

                self.ax.scatter(
                    x, y,
                    s=100,
                    color=colour,
                    edgecolors="black",
                    zorder=5
                )

    def draw_nodes(self, nodes):
        for node in nodes:
            x, y = self.node_positions[node.id]

            self.ax.add_patch(
                Circle(
                    (x, y),
                    self.intersection_radius,
                    facecolor="lightblue",
                    edgecolor="black",
                    linewidth=2,
                    zorder=3
                )
            )

            self.ax.text(
                x, y, str(node.id),
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                zorder=4
            )

    def draw_vehicles(self, nodes):
        for node in nodes:
            for route in node.routes:

                start, end = self.get_route_coordinates(
                    node.id, route.destination_id
                )

                vehicles = sorted(
                    route.vehicles,
                    key=lambda v: v.distance_along_route
                )

                for index, vehicle in enumerate(vehicles):

                    progress = vehicle.distance_along_route / route.length

                    x, y = self.interpolate_position(start, end, progress)

                    colour = "deepskyblue" if isinstance(vehicle, Bike) else "orange"

                    self.ax.scatter(
                        x, y,
                        s=self.vehicle_size,
                        color=colour,
                        edgecolors="black",
                        zorder=6
                    )

                    self.ax.text(
                        x, y + 0.35,
                        str(vehicle.id),
                        fontsize=8,
                        ha="center",
                        zorder=7
                    )

    def draw_environment(self, mas):
        self.ax.clear()

        nodes = mas.nodes

        self.ax.set_title(f"Traffic Simulation | {mas.tick}s")
        self.ax.set_aspect("equal")
        self.ax.axis("off")

        self.draw_routes(nodes)
        self.draw_traffic_lights(nodes)
        self.draw_nodes(nodes)
        self.draw_vehicles(nodes)

        positions = list(self.node_positions.values())

        if positions:
            xs = [p[0] for p in positions]
            ys = [p[1] for p in positions]

            self.ax.set_xlim(min(xs) - 3, max(xs) + 3)
            self.ax.set_ylim(min(ys) - 3, max(ys) + 3)

    def animate(self, mas, vehicles, interval=500):
        self.calculate_node_positions(mas.nodes)

        def initialise():
            self.draw_environment(mas)

        def update(frame): # frame is passed by FuncAnimation, but unused
            mas.update(vehicles, log=False)

            # collect stats and remove vehicles that have finished
            for vehicle in vehicles[:]:
                if vehicle.has_reached_destination:
                    self.record_vehicle_statistics(vehicle)
                    vehicles.remove(vehicle)

            self.draw_environment(mas)

            if not vehicles:
                average = (
                    sum(self.average_speeds) / len(self.average_speeds)
                    if self.average_speeds else 0
                )

                print(
                    f"Time Moving: {self.time_spent_moving}\n"
                    f"Time Stopped: {self.time_spent_waiting}\n"
                    f"Average Speed: {average}"
                )

                self.animation.event_source.stop()

        self.animation = FuncAnimation(
            self.fig,
            update,
            init_func=initialise,
            interval=interval,
            cache_frame_data=False
        )

        plt.show()
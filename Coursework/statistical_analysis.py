import matplotlib.pyplot as plt


class StatisticalAnalysis:
    def __init__(self, network_visualiser):
        self.network_visualiser = network_visualiser

    def create_figure(self):
        car_speeds = self.network_visualiser.car_average_speeds
        bike_speeds = self.network_visualiser.bike_average_speeds
        if not car_speeds and not bike_speeds:
            raise ValueError("No completed car or bike speed data is available.")

        figure, axes = plt.subplots(1, 2, figsize=(12, 5))

        for label, speeds, color in (
            ("Cars", car_speeds, "orange"),
            ("Bikes", bike_speeds, "deepskyblue"),
        ):
            if speeds:
                axes[0].hist(
                    speeds,
                    bins="auto",
                    alpha=0.6,
                    color=color,
                    edgecolor="black",
                    label=label,
                )
                mean_speed = sum(speeds) / len(speeds)
                axes[0].axvline(
                    mean_speed,
                    color=color,
                    linestyle="--",
                    label=f"{label} mean: {mean_speed:.2f} mph",
                )

        axes[0].set_title("Average speed of vehicles")
        axes[0].set_xlabel("Average speed (mph)")
        axes[0].set_ylabel("Number of agents")
        axes[0].legend()

        vehicle_times = [
            (
                "Cars",
                self.network_visualiser.car_count,
                self.network_visualiser.car_time_spent_moving,
                self.network_visualiser.car_time_spent_waiting,
            ),
            (
                "Bikes",
                self.network_visualiser.bike_count,
                self.network_visualiser.bike_time_spent_moving,
                self.network_visualiser.bike_time_spent_waiting,
            ),
        ]
        vehicle_times = [stats for stats in vehicle_times if stats[1] > 0]
        positions = list(range(len(vehicle_times)))
        axes[1].bar(
            [position - 0.2 for position in positions],
            [moving / count for _, count, moving, _ in vehicle_times],
            width=0.4,
            label="Moving",
            color="seagreen",
        )
        axes[1].bar(
            [position + 0.2 for position in positions],
            [waiting / count for _, count, _, waiting in vehicle_times],
            width=0.4,
            label="Waiting",
            color="indianred",
        )
        axes[1].set_xticks(positions)
        axes[1].set_xticklabels([label for label, _, _, _ in vehicle_times])
        axes[1].set_title("Average moving and waiting time by vehicle type")
        axes[1].set_ylabel("Average seconds per vehicle")
        axes[1].legend()

        figure.tight_layout()
        return figure

    def show(self):
        self.create_figure()
        plt.show()

import random

from intersection import Intersection
from traffic_light import TrafficLight, RoundRobinTrafficLight
from visualisation import NetworkVisualiser
from Agents.car import Car
from Agents.bike import Bike
from Agents.agent import Agent
from statistical_analysis import StatisticalAnalysis

class Enviroment:
    def __init__(self):
        self.nodes: list[Intersection] = []
        self.next_route_id = 0
        self.tick = 0

    def add_node(self, grid_position):
        self.nodes.append(Intersection(len(self.nodes), grid_position))

    def add_route(self, node_id, destination, length, direction):
        self.nodes[node_id].add_route(
            route_id=self.next_route_id,
            direction=direction,
            dest=destination,
            length=length,
        )
        self.next_route_id += 1
        
    def add_two_way_route(self, node_id, destination, length):
        self.nodes[node_id].add_route(
            route_id=self.next_route_id,
            dest=destination,
            length=length,
        )
        self.nodes[destination].add_route(
                    route_id=self.next_route_id+1,
                    dest=node_id,
                    length=length,
                )
        self.next_route_id += 2

    def get_intersection(self, id) -> Intersection:
        for node in self.nodes:
            if node.id == id:
                return node
        raise ValueError(f"MAS Cannot find node id {id}")

    def add_traffic_light(self, node_id, green, red, delay):
        tl = TrafficLight()
        tl.set_green(green)
        tl.set_red(red)
        tl.set_delay(delay)
        self.nodes[node_id].add_traffic_light(tl)
        
    def add_traffic_light_rr(self, node_id, green, red, delay):
        tl = RoundRobinTrafficLight()
        tl.set_green(green)
        tl.set_red(red)
        tl.set_delay(delay)
        self.nodes[node_id].add_traffic_light(tl)


    def visualise(self, vehicles):
        NetworkVisualiser().animate(self, vehicles)

    def update(self, vehicles: list[Agent], log: False):
        if log: print(f"--- TICK {self.tick} ---")

        # update traffic lights
        for node in self.nodes:
            if node.traffic_light:
                node.update_traffic_light(self.tick)

        # update agents    
        for agent in vehicles:
            agent.decide(self, self.tick, log)
        
        for agent in vehicles:
            agent.move(log)

                
        self.tick += 1

if __name__ == "__main__":
    mas = Enviroment()
    
    node_positions = [
        (0, 0), # 0
        (0, 1), # 1
        (0, 2), # 2
        (1, 0), # 3
        (1, 1), # 4
        (1, 2), # 5
        (2, 0), # 6
        (2, 1), # 7
        (2, 2), # 8
        (2, 3), # 9
        (4, 0), # 10
        (4, 3), # 11
        (4, 5), # 12
        (5, 3), # 13
    ]
    for position in node_positions:
        mas.add_node(position)
    
    mas.add_two_way_route(node_id=0, destination=1, length=100)
    mas.add_two_way_route(node_id=0, destination=3, length=100)
    mas.add_two_way_route(node_id=1, destination=2, length=100)
    mas.add_two_way_route(node_id=1, destination=4, length=100)
    mas.add_two_way_route(node_id=2, destination=5, length=100)
    mas.add_two_way_route(node_id=3, destination=4, length=100)
    mas.add_two_way_route(node_id=3, destination=6, length=100)
    mas.add_two_way_route(node_id=4, destination=7, length=100)
    mas.add_two_way_route(node_id=5, destination=8, length=100)
    mas.add_two_way_route(node_id=6, destination=10, length=200)
    mas.add_two_way_route(node_id=6, destination=7, length=100)
    mas.add_two_way_route(node_id=7, destination=8, length=100)
    mas.add_two_way_route(node_id=8, destination=9, length=100)
    mas.add_two_way_route(node_id=8, destination=11, length=250)
    mas.add_two_way_route(node_id=9, destination=11, length=200)
    mas.add_two_way_route(node_id=11, destination=12, length=200)
    mas.add_two_way_route(node_id=11, destination=13, length=100)

    mas.add_traffic_light_rr(node_id=1, green=[0], red=[4,2], delay=30)
    mas.add_traffic_light_rr(node_id=3, green=[0], red=[4, 6], delay=30)
    mas.add_traffic_light(node_id=4, green=[1,7], red=[3], delay=30)
    mas.add_traffic_light_rr(node_id=6, green=[7], red=[3, 10], delay=30)
    mas.add_traffic_light_rr(node_id=7, green=[4], red=[6,8], delay=30)
    mas.add_traffic_light(node_id=8, green=[5, 11], red=[7, 9], delay=30)
    mas.add_traffic_light(node_id=11, green=[9, 12], red=[8, 13], delay=30)

    vehicles: list[Agent] = []
    car_amount = 340

    for x in range(car_amount):
        destinations = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
        starting_pos = random.choice(destinations)
        if random.randint(0, 100) <= 20:
                v = Car(id=len(vehicles), speed=random.randint(120, 140)/10, velocity=random.randint(20, 40)/10, padding=4, overtake_speed_min=4, size=random.randint(3,6), starting_pos=starting_pos)
        else:
                v = Bike(id=len(vehicles), speed=random.randint(45, 67)/10, velocity=random.randint(5, 15)/10, padding=0, overtake_speed_min=4, size=2, starting_pos=starting_pos)
        destinations.remove(starting_pos)
        dest = random.choice(destinations)
        v.set_destination(dest, mas)
        vehicles.append(v),

    # manual make vehicles experiments
    # car = Car(id=0, speed=13.4, velocity=4, padding=4, overtake_speed_min=9, size=4, starting_pos=2)
    # car.set_destination(1, mas)
    # vehicles.append(car)
    # car1 = Car(id=1, speed=13.4, velocity=3, padding=4, overtake_speed_min=9, size=4, starting_pos=2)
    # car1.set_destination(1, mas)
    # vehicles.append(car1)
    # bike = Bike(id=2, speed=6.7, velocity=1.5, padding=0, overtake_speed_min=4, size=2, starting_pos=2)
    # bike.set_destination(1, mas)
    # vehicles.append(bike)
    # car2 = Car(id=2, speed=40, velocity=8, size=4, starting_pos=0)
    # car2.set_destination(1, mas)
    # vehicles.append(car2)

    # auto visualised mode
    visualiser = NetworkVisualiser()
    visualiser.animate(mas, vehicles, interval=50)
    StatisticalAnalysis(visualiser).show()

    # manual step through mode
    # while True:
    #     mas.update(vehicles, log=True)
    #     input("")

    #     for agent in vehicles:
    #         if agent.has_reached_destination:
    #             vehicles.remove(agent)

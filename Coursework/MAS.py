import random

from intersection import Intersection
from traffic_light import TrafficLight, RoundRobinTrafficLight
from visualisation import NetworkVisualiser
from Agents.car import Car
from Agents.agent import Agent

class Enviroment:
    def __init__(self):
        self.nodes: list[Intersection] = []
        self.next_route_id = 0
        self.tick = 0

    def add_node(self):
        self.nodes.append(Intersection(len(self.nodes)))

    def add_route(self, node_id, destination, length, direction):
        self.nodes[node_id].add_route(
            route_id=self.next_route_id,
            direction=direction,
            dest=destination,
            length=length,
        )
        self.next_route_id += 1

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
    
    mas.add_node()
    mas.add_node()
    mas.add_node()
    # mas.add_node()
    # mas.add_node()

    mas.add_route(node_id=0, destination=1, length=200, direction=180)
    mas.add_route(node_id=1, destination=0, length=200, direction=180+180)
   
    mas.add_route(node_id=0, destination=2, length=200, direction=90)
    mas.add_route(node_id=2, destination=0, length=200, direction=90+180)

    # mas.add_route(node_id=1, destination=2, length=400, direction=45)
    # mas.add_route(node_id=2, destination=1, length=400, direction=45+180)

    # mas.add_route(node_id=3, destination=1, length=800, direction=45)
    # mas.add_route(node_id=1, destination=3, length=800, direction=45+180)

    # mas.add_route(node_id=3, destination=2, length=600, direction=45)
    # mas.add_route(node_id=2, destination=3, length=600, direction=45+180)

    # mas.add_route(node_id=4, destination=0, length=200, direction=45)
    # mas.add_route(node_id=0, destination=4, length=200, direction=45+180)

    # mas.add_route(node_id=4, destination=2, length=350, direction=45)
    # mas.add_route(node_id=2, destination=4, length=350, direction=45+180)

    mas.add_traffic_light(node_id=0, green=[0], red=[1,2], delay=10)
    mas.add_traffic_light(node_id=1, green=[0], red=[1], delay=10)
    mas.add_traffic_light(node_id=2, green=[0], red=[2], delay=10)


    # mas.add_traffic_light(node_id=2, green=[1, 4], red=[3, 0], delay=25)

    # mas.add_traffic_light(node_id=3, green=[2], red=[1], delay=20)



    vehicles: list[Agent] = []


    car_amount = 50

    for x in range(car_amount):
        destinations = [0, 1, 2]
        starting_pos = random.choice(destinations)
        car = Car(id=len(vehicles), speed=random.randrange(20,60,4), velocity=random.randint(3,10), size=random.randint(3,6), starting_pos=starting_pos)
        destinations.remove(starting_pos)
        dest = random.choice(destinations)
        car.set_destination(dest, mas)
        vehicles.append(car)



    # car = Car(id=0, speed=40, velocity=2, size=4, starting_pos=0)
    # car.set_destination(1, mas)
    # vehicles.append(car)
    # car1 = Car(id=1, speed=40, velocity=12, size=4, starting_pos=0)
    # car1.set_destination(1, mas)
    # vehicles.append(car1)
    # car2 = Car(id=2, speed=40, velocity=8, size=4, starting_pos=0)
    # car2.set_destination(1, mas)
    # vehicles.append(car2)

    visualiser = NetworkVisualiser()
    visualiser.animate(mas, vehicles, interval=0)

    # while True:
    #     mas.update(vehicles, log=True)
    #     # print(vehicles[0].info())
    #     input("")

    #     for agent in vehicles:
    #         if agent.has_reached_destination:
    #             vehicles.remove(agent)

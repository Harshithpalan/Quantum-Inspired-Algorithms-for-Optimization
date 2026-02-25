import numpy as np
import random
from .tsp_core import TSPCore

class SimulatedAnnealingSolver:
    def __init__(self, cities, initial_temp=100.0, cooling_rate=0.995, max_iter=1000):
        self.cities = cities
        self.num_cities = len(cities)
        self.temp = initial_temp
        self.cooling_rate = cooling_rate
        self.max_iter = max_iter

    def solve(self, callback=None):
        # Initial random path
        current_path = list(range(self.num_cities))
        random.shuffle(current_path)
        current_dist = TSPCore.calculate_distance(current_path, self.cities)
        
        best_path = list(current_path)
        best_dist = current_dist

        history = []

        for i in range(self.max_iter):
            # Propose a neighbor (2-opt swap)
            new_path = list(current_path)
            if self.num_cities >= 2:
                a, b = random.sample(range(self.num_cities), 2)
                new_path[a], new_path[b] = new_path[b], new_path[a]
            
            new_dist = TSPCore.calculate_distance(new_path, self.cities)
            
            # Acceptance probability
            delta_e = new_dist - current_dist
            if delta_e < 0 or random.random() < np.exp(-delta_e / self.temp):
                current_path = new_path
                current_dist = new_dist
                
                if current_dist < best_dist:
                    best_dist = current_dist
                    best_path = list(current_path)

            self.temp *= self.cooling_rate
            
            if callback and i % 10 == 0:
                callback(i, current_dist, current_path)
                
            history.append({"iteration": i, "distance": current_dist, "path": current_path})

        return best_path, best_dist, history

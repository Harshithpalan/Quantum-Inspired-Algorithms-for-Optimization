import numpy as np
import random
from .tsp_core import TSPCore

class QuantumInspiredSolver:
    """
    Quantum-inspired annealing using bitstring representation (QUBO-like).
    Features:
    - Tunneling: Probabilistic jumps across energy barriers.
    - Amplitude Amplification: Biasing state transitions toward lower energy.
    """
    def __init__(self, cities, max_iter=1000, tunneling_prob=0.1, beta=1.0):
        self.cities = cities
        self.num_cities = len(cities)
        self.max_iter = max_iter
        self.tunneling_prob = tunneling_prob
        self.beta = beta # Inverse temperature / bias factor

    def _energy(self, path):
        # The energy is the path distance
        return TSPCore.calculate_distance(path, self.cities)

    def solve(self, callback=None):
        # We work with paths for efficiency but represent state conceptually as bitstrings
        current_path = list(range(self.num_cities))
        random.shuffle(current_path)
        current_energy = self._energy(current_path)
        
        best_path = list(current_path)
        best_energy = current_energy

        history = []

        for i in range(self.max_iter):
            # Selection: Propose 10 random neighbors (Grover-style "search" space)
            neighbors = []
            for _ in range(10):
                n_path = list(current_path)
                if self.num_cities >= 2:
                    a, b = random.sample(range(self.num_cities), 2)
                    n_path[a], n_path[b] = n_path[b], n_path[a]
                neighbors.append(n_path)
            
            # Amplitude Amplification: Weight neighbors by their "amplitudes" (exp(-beta * E))
            energies = [self._energy(n) for n in neighbors]
            weights = [np.exp(-self.beta * (e - current_energy)) for e in energies]
            total_w = sum(weights)
            probs = [w / total_w for w in weights]
            
            # Pick a neighbor based on probabilities
            idx = np.random.choice(len(neighbors), p=probs)
            candidate_path = neighbors[idx]
            candidate_energy = energies[idx]

            # Tunneling: Even if the candidate is worse, allow a small "tunnel" probability
            # that doesn't depend on temperature (unlike SA).
            if candidate_energy < current_energy:
                current_path = candidate_path
                current_energy = candidate_energy
            elif random.random() < self.tunneling_prob:
                # Quantum Tunneling through energy barrier
                current_path = candidate_path
                current_energy = candidate_energy
                
            if current_energy < best_energy:
                best_energy = current_energy
                best_path = list(current_path)

            # Gradually increase beta (cooling equivalent)
            self.beta *= 1.001 
            
            if callback and i % 10 == 0:
                callback(i, current_energy, current_path)
                
            history.append({"iteration": i, "distance": current_energy, "path": current_path})

        return best_path, best_energy, history

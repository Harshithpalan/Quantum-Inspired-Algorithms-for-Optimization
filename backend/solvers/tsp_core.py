import numpy as np

class TSPCore:
    @staticmethod
    def calculate_distance(path, cities):
        """
        path: list of city indices
        cities: list of [x, y] coordinates
        """
        dist = 0
        for i in range(len(path)):
            c1 = cities[path[i]]
            c2 = cities[path[(i + 1) % len(path)]]
            dist += np.sqrt((c1[0] - c2[0])**2 + (c1[1] - c2[1])**2)
        return dist

    @staticmethod
    def bitstring_to_path(bitstring, num_cities):
        """
        Converts a bitstring (N^2 bits) to a path.
        Expects bitstring to be a 1D array/list of length num_cities^2.
        """
        matrix = np.array(bitstring).reshape((num_cities, num_cities))
        path = []
        for j in range(num_cities):
            # For each position j, find which city i is set (highest value or first 1)
            city_idx = np.argmax(matrix[:, j])
            path.append(int(city_idx))
        return path

    @staticmethod
    def path_to_bitstring(path, num_cities):
        bitstring = np.zeros((num_cities, num_cities))
        for j, city_idx in enumerate(path):
            bitstring[city_idx, j] = 1
        return bitstring.flatten().tolist()

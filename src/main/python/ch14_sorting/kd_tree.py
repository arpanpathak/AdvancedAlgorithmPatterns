import heapq

def distance_sq(p1, p2):
    return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2

class KDTree:
    def __init__(self):
        self.root = None

    def insert(self, point, depth=0):
        if self.root is None:
            self.root = (point, depth, None, None)
            return
        node, d, _, _ = self.root
        axis = d % 2
        if point[axis] < node[axis]:
            self._insert_left(self.root, point, d + 1)
        else:
            self._insert_right(self.root, point, d + 1)

    # (simplified recursive insert; see the repo for the full version)
    def _insert_left(self, node, point, depth):
        if node[2] is None:
            node[2] = (point, depth, None, None)
        else:
            axis = depth % 2
            if point[axis] < node[2][0][axis]:
                self._insert_left(node[2], point, depth + 1)
            else:
                self._insert_right(node[2], point, depth + 1)

    def _insert_right(self, node, point, depth):
        if node[3] is None:
            node[3] = (point, depth, None, None)
        else:
            axis = depth % 2
            if point[axis] < node[3][0][axis]:
                self._insert_left(node[3], point, depth + 1)
            else:
                self._insert_right(node[3], point, depth + 1)

    def find_k_nearest(self, query, k):
        best = []   # max-heap via negative distances
        def search(node):
            if node is None:
                return
            point, depth, left, right = node
            d = distance_sq(query, point)
            if len(best) < k:
                heapq.heappush(best, (-d, point))
            elif d < -best[0][0]:
                heapq.heapreplace(best, (-d, point))

            axis = depth % 2
            near, far = (left, right) if query[axis] < point[axis] else (right, left)
            search(near)

            split_dist = (query[axis] - point[axis]) ** 2
            if len(best) < k or split_dist < -best[0][0]:
                search(far)

        search(self.root)
        return [p for _, p in sorted(best, key=lambda t: -t[0])]

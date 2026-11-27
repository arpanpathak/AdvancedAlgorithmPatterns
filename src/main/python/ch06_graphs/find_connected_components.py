from collections import deque
from typing import TypeVar

T = TypeVar("T")

def find_connected_components(adjacency_list: dict[T, list[T]]) -> list[set[T]]:
    visited: set[T] = set()
    components: list[set[T]] = []

    for start in adjacency_list:
        if start in visited:
            continue

        visited.add(start)
        component: set[T] = set()
        queue: deque[T] = deque([start])

        while queue:
            node = queue.popleft()
            component.add(node)

            for neighbor in adjacency_list.get(node, ()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        components.append(component)

    return components

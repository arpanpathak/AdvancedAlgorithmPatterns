from collections import deque

def num_buses_to_destination(routes: list[list[int]], source: int, target: int) -> int:
    """
    @param routes: bus -> stops
    @param source: start stop
    @param target: target stop
    @return:       fewest buses, or -1
    """
    if source == target:
        return 0

    graph = {}                                   # stop -> buses through it

    for bus, stops in enumerate(routes):
        for stop in stops:
            graph.setdefault(stop, []).append(bus)

    queue = deque([(source, 0)])
    visited_buses = set()
    visited_stops = {source}

    while queue:
        stop, count = queue.popleft()

        if stop == target:
            return count

        for bus in graph.get(stop, []):
            if bus not in visited_buses:
                visited_buses.add(bus)

                for s in routes[bus]:
                    if s not in visited_stops:
                        visited_stops.add(s)
                        queue.append((s, count + 1))

    return -1

import heapq

def min_refuel_stops(target: int, start_fuel: int, stations: list[list[int]]) -> int:
    """
    @param target:      destination distance
    @param start_fuel:  initial fuel
    @param stations:    stations[i] = [position, fuel]
    @return:            minimum refueling stops, or -1 if unreachable
    """
    max_heap = []                      # fuels of reachable stations (negated for max)
    fuel = start_fuel
    stops = 0
    i = 0

    while fuel < target:
        while i < len(stations) and stations[i][0] <= fuel:   # reachable stations join the heap
            heapq.heappush(max_heap, -stations[i][1])
            i += 1
        if not max_heap:
            return -1                  # stuck with no saved options

        fuel += -heapq.heappop(max_heap)    # retroactively take the best station
        stops += 1

    return stops

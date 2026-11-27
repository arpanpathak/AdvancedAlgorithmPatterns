def latest_time_catch_the_bus(buses: list[int], passengers: list[int], capacity: int) -> int:
    """
    @param buses:      bus times
    @param passengers: passenger times
    @param capacity:   seats per bus
    @return:           latest catch time
    """
    buses.sort()
    passengers.sort()

    idx = 0
    count = 0

    for bus in buses:
        count = 0

        while idx < len(passengers) and count < capacity and passengers[idx] <= bus:
            idx += 1
            count += 1

    latest = buses[-1] if count < capacity else passengers[idx - 1]

    i = idx - 1

    while i >= 0 and passengers[i] == latest:
        latest -= 1
        i -= 1

    return latest

def car_fleet(target: int, position: list[int], speed: list[int]) -> int:
    """
    @param target:   destination distance
    @param position: position[i] of car i
    @param speed:    speed[i] of car i
    @return:         number of fleets reaching the target
    """
    cars = sorted(zip(position, speed), reverse=True)    # position descending
    fleets = 0
    slowest = 0.0

    for pos, spd in cars:
        eta = (target - pos) / spd
        if eta > slowest:                                # later than the fleet ahead: new fleet
            fleets += 1
            slowest = eta

    return fleets

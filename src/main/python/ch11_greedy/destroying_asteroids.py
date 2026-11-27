def asteroids_destroyed(mass: int, asteroids: list[int]) -> bool:
    """
    @param mass:      starting mass
    @param asteroids: asteroid masses
    @return:          true iff all can be destroyed
    """
    current = mass

    for a in sorted(asteroids):
        if a > current:
            return False
        current += a

    return True

def maximum_population(logs: list[list[int]]) -> int:
    """
    @param logs: [birth, death] pairs
    @return:     earliest peak-population year
    """
    delta = [0] * 2051

    for birth, death in logs:
        delta[birth] += 1
        delta[death] -= 1

    population = best = 0
    year = 1950

    for y in range(1950, 2051):
        population += delta[y]
        if population > best:
            best = population
            year = y

    return year

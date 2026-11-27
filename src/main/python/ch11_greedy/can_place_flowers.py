def can_place_flowers(flowerbed: list[int], n: int) -> bool:
    """
    @param flowerbed: 0=empty, 1=planted
    @param n:          flowers to plant
    @return:          true iff n flowers can be planted non-adjacently
    """
    planted = 0

    for i in range(len(flowerbed)):
        left = i == 0 or flowerbed[i - 1] == 0
        right = i == len(flowerbed) - 1 or flowerbed[i + 1] == 0

        if flowerbed[i] == 0 and left and right:
            planted += 1
            flowerbed[i] = 1                # plant: block the neighbors

        if planted >= n:
            return True                     # early exit

    return False

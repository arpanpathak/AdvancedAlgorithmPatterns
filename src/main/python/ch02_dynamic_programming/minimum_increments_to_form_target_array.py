def min_number_operations(target: list[int]) -> int:
    operations = target[0]

    for i in range(1, len(target)):
        if target[i] > target[i - 1]:
            operations += target[i] - target[i - 1]

    return operations

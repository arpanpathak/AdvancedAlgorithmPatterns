def can_see_persons_count(heights: list[int]) -> list[int]:
    n = len(heights)
    answer = [0] * n
    stack: list[int] = []

    for i in range(n - 1, -1, -1):
        visible = 0

        while stack and heights[i] > stack[-1]:
            stack.pop()
            visible += 1
        if stack:
            visible += 1
        answer[i] = visible
        stack.append(heights[i])

    return answer

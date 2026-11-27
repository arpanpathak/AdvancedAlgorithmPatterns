def maximal_rectangle(matrix: list[list[str]]) -> int:
    """
    @param matrix: binary matrix
    @return:       max all-1s rectangle area
    """
    def largest_rectangle_area(heights):
        stack = []
        best = 0

        for i, h in enumerate(heights + [0]):
            while stack and heights[stack[-1]] > h:
                height = heights[stack.pop()]
                width = i if not stack else i - stack[-1] - 1
                best = max(best, height * width)
            stack.append(i)

        return best

    if not matrix:
        return 0

    heights = [0] * len(matrix[0])
    best = 0

    for row in matrix:
        for c, cell in enumerate(row):
            heights[c] = heights[c] + 1 if cell == "1" else 0
        best = max(best, largest_rectangle_area(heights))

    return best

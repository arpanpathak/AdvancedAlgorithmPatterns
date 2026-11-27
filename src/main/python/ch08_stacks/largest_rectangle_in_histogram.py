def largest_rectangle_area(heights: list[int]) -> int:
    """
    @param heights: bar heights
    @return:        area of the largest rectangle in the histogram
    """
    heights = heights + [0]                          # sentinel: pops every bar at the end
    stack = []                                       # indices, increasing heights
    max_area = 0

    for i, h in enumerate(heights):
        while stack and heights[stack[-1]] > h:
            height = heights[stack.pop()]
            width = i if not stack else i - stack[-1] - 1
            max_area = max(max_area, height * width)
        stack.append(i)

    return max_area

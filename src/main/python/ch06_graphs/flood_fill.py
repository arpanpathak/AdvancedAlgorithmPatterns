def flood_fill(image: list[list[int]], sr: int, sc: int, color: int) -> list[list[int]]:
    """
    @param image: pixel grid
    @param sr:    start row
    @param sc:    start column
    @param color: new color for the connected region
    @return:      the painted grid
    """
    start_color = image[sr][sc]
    if start_color == color:
        return image                     # nothing to do

    def dfs(r: int, c: int) -> None:
        if r < 0 or r >= len(image) or c < 0 or c >= len(image[0]) or image[r][c] != start_color:
            return
        image[r][c] = color              # paint
        dfs(r + 1, c); dfs(r - 1, c)     # down, up
        dfs(r, c + 1); dfs(r, c - 1)     # right, left

    dfs(sr, sc)
    return image

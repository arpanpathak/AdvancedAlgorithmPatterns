class PathWithMaximumGold:
    DIRS = ((0, 1), (0, -1), (1, 0), (-1, 0))

    def get_maximum_gold(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def dfs(r: int, c: int) -> int:
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == 0:
                return 0

            gold = grid[r][c]
            grid[r][c] = 0

            max_sub_path = 0

            for dr, dc in self.DIRS:
                max_sub_path = max(max_sub_path, dfs(r + dr, c + dc))

            grid[r][c] = gold
            return gold + max_sub_path

        best = 0

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] > 0:
                    best = max(best, dfs(r, c))

        return best

class MinimumCostHomecomingOfARobot:
    def min_cost(
        self,
        start_pos: list[int],
        home_pos: list[int],
        row_costs: list[int],
        col_costs: list[int],
    ) -> int:
        total_cost = 0

        r = start_pos[0]
        step_r = 1 if r < home_pos[0] else -1

        while r != home_pos[0]:
            r += step_r
            total_cost += row_costs[r]

        c = start_pos[1]
        step_c = 1 if c < home_pos[1] else -1

        while c != home_pos[1]:
            c += step_c
            total_cost += col_costs[c]

        return total_cost

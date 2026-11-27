impl Solution {
    pub fn min_cost(
        start_pos: Vec<i32>,
        home_pos: Vec<i32>,
        row_costs: Vec<i32>,
        col_costs: Vec<i32>,
    ) -> i32 {
        let mut total_cost = 0;

        let mut r = start_pos[0] as usize;
        let target_r = home_pos[0] as usize;

        while r != target_r {
            if r < target_r {
                r += 1;
            } else {
                r -= 1;
            }
            total_cost += row_costs[r];
        }

        let mut c = start_pos[1] as usize;
        let target_c = home_pos[1] as usize;

        while c != target_c {
            if c < target_c {
                c += 1;
            } else {
                c -= 1;
            }
            total_cost += col_costs[c];
        }

        total_cost
    }
}

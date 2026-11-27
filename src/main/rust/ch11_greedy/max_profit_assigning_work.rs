impl Solution {
    /// @param difficulty task difficulties
    /// @param profit     task profits
    /// @param worker     worker abilities
    /// @return           max total profit
    pub fn max_profit_assignment(
        difficulty: Vec<i32>,
        profit: Vec<i32>,
        mut worker: Vec<i32>,
    ) -> i32 {
        let mut tasks: Vec<(i32, i32)> = difficulty.into_iter().zip(profit).collect();
        tasks.sort_unstable();
        worker.sort_unstable();

        let (mut idx, mut best, mut total) = (0, 0, 0);

        for ability in worker {
            while idx < tasks.len() && tasks[idx].0 <= ability {
                best = best.max(tasks[idx].1);
                idx += 1;
            }
            total += best;
        }

        total
    }
}

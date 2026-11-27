impl Solution {
    /// @param candidates distinct positive numbers (unlimited use each)
    /// @param target     sum to reach
    /// @return           all combinations summing to target
    pub fn combination_sum(candidates: Vec<i32>, target: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut current = Vec::new();

        fn dfs(start: usize, remaining: i32, candidates: &[i32],
               current: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if remaining == 0 {
                result.push(current.clone());
                return;
            }
            if remaining < 0 || start >= candidates.len() {
                return;
            }

            current.push(candidates[start]);
            dfs(start, remaining - candidates[start], candidates, current, result);
            current.pop();
            dfs(start + 1, remaining, candidates, current, result);
        }

        dfs(0, target, &candidates, &mut current, &mut result);
        result
    }
}

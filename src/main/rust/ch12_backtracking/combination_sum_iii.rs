impl Solution {
    /// @param k how many numbers
    /// @param n target sum
    /// @return  all k distinct 1..9 numbers summing to n
    pub fn combination_sum3(k: i32, n: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();

        fn dfs(k: i32, remaining: i32, start: i32, cur: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if cur.len() == k as usize && remaining == 0 {
                result.push(cur.clone());
                return;
            }

            for i in start..=9 {
                if remaining - i < 0 { break; }    // prune: too big
                cur.push(i);
                dfs(k, remaining - i, i + 1, cur, result);
                cur.pop();                         // undo
            }
        }

        dfs(k, n, 1, &mut Vec::new(), &mut result);
        result
    }
}

impl Solution {
    /// @param stones the number of stones in each pile (in order)
    /// @param k      exactly k consecutive piles must be merged at each step
    /// @return       the minimum total merge cost, or -1 if impossible
    pub fn merge_stones(stones: Vec<i32>, k: i32) -> i32 {
        let n = stones.len();
        let k = k as usize;
        if (n - 1) % (k - 1) != 0 {
            return -1;
        }
        let mut prefix = vec![0i32; n + 1];

        for i in 0..n {
            prefix[i + 1] = prefix[i] + stones[i];
        }

        let mut memo = vec![vec![vec![-1i32; k + 1]; n]; n];
        fn solve(
            memo: &mut [Vec<Vec<i32>>],
            prefix: &[i32],
            k: usize,
            i: usize,
            j: usize,
            m: usize,
        ) -> i32 {
            if memo[i][j][m] != -1 {
                return memo[i][j][m];
            }
            let result = if i == j {
                if m == 1 { 0 } else { i32::MAX }
            } else if m == 1 {
                let sub = solve(memo, prefix, k, i, j, k);
                if sub == i32::MAX { i32::MAX } else { sub + prefix[j + 1] - prefix[i] }
            } else {
                (i..j)
                    .step_by(k - 1)
                    .filter_map(|p| {
                        let left = solve(memo, prefix, k, i, p, 1);
                        let right = solve(memo, prefix, k, p + 1, j, m - 1);
                        (left != i32::MAX && right != i32::MAX).then_some(left + right)
                    })
                    .min()
                    .unwrap_or(i32::MAX)
            };
            memo[i][j][m] = result;
            result
        }
        solve(&mut memo, &prefix, k, 0, n - 1, 1)
    }
}

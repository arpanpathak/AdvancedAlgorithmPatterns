impl Solution {
    /// @param nums balloon values
    /// @return     max coins from bursting all balloons
    pub fn max_coins(nums: Vec<i32>) -> i32 {
        let n = nums.len();
        let mut a = vec![1; n + 2];          // sentinels

        for (i, &v) in nums.iter().enumerate() { a[i + 1] = v; }

        let mut dp = vec![vec![0i32; n + 2]; n + 2];

        for len in 1..=n {
            for left in 1..=(n - len + 1) {
                let right = left + len - 1;

                for k in left..=right {
                    dp[left][right] = dp[left][right].max(
                        a[left - 1] * a[k] * a[right + 1] + dp[left][k - 1] + dp[k + 1][right]);
                }
            }
        }
        dp[1][n]
    }
}

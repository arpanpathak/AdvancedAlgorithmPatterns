impl Solution {
    /// @param n    the length of the stick
    /// @param cuts the positions where cuts must be made (any order)
    /// @return     the minimum total cost to make all cuts
    pub fn min_cost(n: i32, mut cuts: Vec<i32>) -> i32 {
        cuts.sort_unstable();
        let mut points = Vec::with_capacity(cuts.len() + 2);
        points.push(0);
        points.extend(cuts);
        points.push(n);

        let m = points.len();
        let mut memo = vec![vec![-1; m]; m];
        fn solve(points: &[i32], memo: &mut [Vec<i32>], left: usize, right: usize) -> i32 {
            if left + 1 >= right {
                return 0;
            }
            if memo[left][right] != -1 {
                return memo[left][right];
            }
            let cost = points[right] - points[left];
            let best = (left + 1..right)
                .map(|k| cost + solve(points, memo, left, k) + solve(points, memo, k, right))
                .min()
                .unwrap_or(0);
            memo[left][right] = best;
            best
        }
        solve(&points, &mut memo, 0, m - 1)
    }
}

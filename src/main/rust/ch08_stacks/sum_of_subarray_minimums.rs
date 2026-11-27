impl Solution {
    /// @param arr input array
    /// @return    sum of subarray minimums mod 1e9+7
    pub fn sum_subarray_mins(arr: Vec<i32>) -> i32 {
        const MOD: i64 = 1_000_000_007;
        let n = arr.len();
        let mut left = vec![0i64; n];
        let mut right = vec![0i64; n];
        let mut stack: Vec<usize> = Vec::with_capacity(n);

        for i in 0..n {
            while stack.last().is_some_and(|&j| arr[j] >= arr[i]) {
                stack.pop();
            }
            left[i] = stack.last().map_or(-1, |&j| j as i64);
            stack.push(i);
        }

        stack.clear();

        for i in (0..n).rev() {
            while stack.last().is_some_and(|&j| arr[j] > arr[i]) {
                stack.pop();
            }
            right[i] = stack.last().map_or(n as i64, |&j| j as i64);
            stack.push(i);
        }

        let sum = (0..n).fold(0i64, |acc, i| {
            (acc + arr[i] as i64 * (i as i64 - left[i]) * (right[i] - i as i64)) % MOD
        });
        sum as i32
    }
}

impl Solution {
    /// @param arr input array
    /// @return    max number of sortable chunks
    pub fn max_chunks_to_sorted(arr: Vec<i32>) -> i32 {
        let n = arr.len();
        if n == 0 {
            return 0;
        }
        let mut left_max = vec![arr[0]; n];
        let mut right_min = vec![arr[n - 1]; n];

        for i in 1..n {
            left_max[i] = left_max[i - 1].max(arr[i]);
        }

        for i in (0..n - 1).rev() {
            right_min[i] = right_min[i + 1].min(arr[i]);
        }

        1 + (0..n - 1).filter(|&i| left_max[i] <= right_min[i + 1]).count() as i32
    }
}

impl Solution {
    /// @param arr input array
    /// @return    longest mountain length
    pub fn longest_mountain(arr: Vec<i32>) -> i32 {
        let n = arr.len();
        let (mut best, mut i) = (0, 1);

        while i + 1 < n {
            if arr[i - 1] >= arr[i] || arr[i] <= arr[i + 1] {
                i += 1;
                continue;
            }

            let (mut left, mut right) = (i - 1, i + 1);

            while left > 0 && arr[left - 1] < arr[left] {
                left -= 1;
            }

            while right + 1 < n && arr[right] > arr[right + 1] {
                right += 1;
            }

            best = best.max(right - left + 1);
            i = right;
        }
        best as i32
    }
}

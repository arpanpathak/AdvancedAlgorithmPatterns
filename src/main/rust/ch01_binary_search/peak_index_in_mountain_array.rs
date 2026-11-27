impl Solution {
    /// @param arr a mountain array (strictly increases then strictly decreases)
    /// @return    the index of the single peak
    pub fn peak_index_in_mountain_array(arr: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, arr.len() - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            if arr[mid + 1] > arr[mid] {
                left = mid + 1;
            } else if mid == 0 {
                break;
            } else {
                right = mid - 1;
            }
        }
        left as i32
    }
}

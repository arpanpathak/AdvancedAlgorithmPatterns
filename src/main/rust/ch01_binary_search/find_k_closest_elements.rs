impl Solution {
    /// @param arr the sorted array to search in
    /// @param k   the number of closest elements to return
    /// @param x   the target value to be close to
    /// @return    the k closest elements, in sorted order
    pub fn find_closest_elements(arr: Vec<i32>, k: i32, x: i32) -> Vec<i32> {
        let k = k as usize;
        let (mut left, mut right) = (0usize, arr.len() - k);

        while left < right {
            let mid = left + (right - left) / 2;
            if x - arr[mid] > arr[mid + k] - x {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        arr[left..left + k].to_vec()
    }
}

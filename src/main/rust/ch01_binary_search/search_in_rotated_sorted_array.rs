impl Solution {
    /// @param nums   the rotated sorted array (distinct values)
    /// @param target the value to find
    /// @return       the index of target, or -1 if it is absent
    pub fn search(nums: Vec<i32>, target: i32) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut start, mut end) = (0usize, nums.len() - 1);

        while start <= end {
            let mid = start + (end - start) / 2;
            if nums[mid] == target {
                return mid as i32;
            }

            if nums[start] <= nums[mid] { // left half sorted
                if nums[start] <= target && target < nums[mid] {
                    if mid == 0 { break; }
                    end = mid - 1;
                } else {
                    start = mid + 1;
                }
            } else if nums[mid] < target && target <= nums[end] { // right half sorted
                start = mid + 1;
            } else {
                if mid == 0 { break; }
                end = mid - 1;
            }
        }
        -1
    }
}

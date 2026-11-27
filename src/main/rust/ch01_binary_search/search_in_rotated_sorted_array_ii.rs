impl Solution {
    /// @param nums   rotated sorted array with duplicates
    /// @param target search value
    /// @return       true iff found
    pub fn search(nums: Vec<i32>, target: i32) -> bool {
        if nums.is_empty() {
            return false;
        }
        let (mut left, mut right) = (0usize, nums.len() - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            if nums[mid] == target {
                return true;
            }

            if nums[left] == nums[mid] {
                left += 1;
            } else if nums[left] < nums[mid] {
                if (nums[left]..=nums[mid]).contains(&target) {
                    if mid == 0 { break; }
                    right = mid - 1;
                } else {
                    left = mid + 1;
                }
            } else if (nums[mid]..=nums[right]).contains(&target) {
                left = mid + 1;
            } else {
                if mid == 0 { break; }
                right = mid - 1;
            }
        }

        false
    }
}

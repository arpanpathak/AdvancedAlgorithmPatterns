impl Solution {
    /// @param nums   the sorted array (may contain duplicates)
    /// @param target the value whose range of occurrences to find
    /// @return       [firstIndex, lastIndex], or [-1, -1] if target is absent
    pub fn search_range(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let first = Self::binary_search(&nums, target, true);
        if first == -1 {
            return vec![-1, -1];
        }
        let last = Self::binary_search(&nums, target, false);
        vec![first, last]
    }

    /// @param nums       the sorted array
    /// @param target     the value to locate
    /// @param find_first true for leftmost occurrence, false for rightmost
    /// @return           the requested boundary index, or -1 if absent
    fn binary_search(nums: &[i32], target: i32, find_first: bool) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut left, mut right, mut result) = (0usize, nums.len() - 1, -1i32);

        while left <= right {
            let mid = left + (right - left) / 2;
            if nums[mid] == target {
                result = mid as i32;
                if find_first {
                    if mid == 0 { break; }
                    right = mid - 1;
                } else {
                    left = mid + 1;
                }
            } else if nums[mid] < target {
                left = mid + 1;
            } else {
                if mid == 0 { break; }
                right = mid - 1;
            }
        }

        result
    }
}

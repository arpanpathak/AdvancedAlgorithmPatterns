impl Solution {
    /// @param nums the input array (boundaries treated as +infinity)
    /// @return     the value of any valley element, or -1 if nums is empty
    pub fn find_valley(nums: Vec<i32>) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut left, mut right) = (0usize, nums.len());

        while left < right {
            let mid = left + (right - left) / 2;
            let left_neighbor = nums.get(mid.wrapping_sub(1)).map_or(i32::MAX, |&v| v);
            let right_neighbor = nums.get(mid + 1).map_or(i32::MAX, |&v| v);
            if nums[mid] < left_neighbor && nums[mid] < right_neighbor {
                return nums[mid];
            }
            if nums[mid] > right_neighbor {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        -1
    }
}

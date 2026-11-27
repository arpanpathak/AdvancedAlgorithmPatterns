impl Solution {
    /// @param nums the sorted array where every value repeats twice except one
    /// @return     the value that appears exactly once
    pub fn single_non_duplicate(nums: Vec<i32>) -> i32 {
        let (mut low, mut high) = (0usize, nums.len() - 1);

        while low < high {
            let mut mid = low + (high - low) / 2;
            if mid % 2 == 1 {
                mid -= 1;                  // make mid even
            }
            if nums[mid] == nums[mid + 1] {
                low = mid + 2;             // pair intact -> right side
            } else {
                high = mid;                // pair broken -> at or left
            }
        }
        nums[low]
    }
}

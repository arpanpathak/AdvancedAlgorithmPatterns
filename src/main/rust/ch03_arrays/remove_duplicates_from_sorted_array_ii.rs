impl Solution {
    /// @param nums sorted array (mutated)
    /// @return     new length with <= 2 of each value
    pub fn remove_duplicates(nums: &mut Vec<i32>) -> i32 {
        if nums.is_empty() {
            return 0;
        }
        let mut index = 0;
        let mut count = 1;

        for i in 1..nums.len() {
            count = if nums[i] == nums[i - 1] { count + 1 } else { 1 };

            if count <= 2 {
                index += 1;
                nums[index] = nums[i];
            }
        }
        index as i32 + 1
    }
}

impl Solution {
    /// @param nums sorted array (modified in place)
    /// @return     new length with unique prefix
    pub fn remove_duplicates(nums: &mut Vec<i32>) -> i32 {
        let mut write = 0;

        for i in 1..nums.len() {
            if nums[write] != nums[i] {
                write += 1;
                nums[write] = nums[i];
            }
        }
        write as i32 + 1
    }
}

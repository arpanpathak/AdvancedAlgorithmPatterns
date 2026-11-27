impl Solution {
    /// @param nums input array
    /// @return     leftmost pivot index, or -1
    pub fn pivot_index(nums: Vec<i32>) -> i32 {
        let total: i32 = nums.iter().sum();
        let mut prefix = 0;

        for (i, &num) in nums.iter().enumerate() {
            if prefix == total - prefix - num { return i as i32; }
            prefix += num;
        }
        -1
    }
}

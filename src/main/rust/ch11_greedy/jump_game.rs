impl Solution {
    /// @param nums nums[i] = max jump length from index i
    /// @return     true iff index n-1 is reachable from index 0
    pub fn can_jump(nums: Vec<i32>) -> bool {
        let mut max_reach = 0usize;

        for (i, &jump) in nums.iter().enumerate() {
            if i > max_reach {
                return false;
            }
            max_reach = max_reach.max(i + jump as usize);
            if max_reach >= nums.len() - 1 {
                return true;
            }
        }

        true
    }
}

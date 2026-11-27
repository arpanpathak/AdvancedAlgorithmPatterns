impl Solution {
    /// @param nums length n+1, values in [1, n], exactly one duplicate
    /// @return     the duplicate value
    pub fn find_duplicate(nums: Vec<i32>) -> i32 {
        let mut slow = nums[0] as usize;
        let mut fast = nums[0] as usize;

        loop {                             // phase 1: meet inside the cycle
            slow = nums[slow] as usize;
            fast = nums[nums[fast] as usize] as usize;
            if slow == fast {
                break;
            }
        }

        slow = nums[0] as usize;           // phase 2: walk to the cycle entry

        while slow != fast {
            slow = nums[slow] as usize;
            fast = nums[fast] as usize;
        }
        slow as i32
    }
}

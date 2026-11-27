impl Solution {
    /// @param nums input array
    /// @return     true iff a 132 pattern exists
    pub fn find132pattern(nums: Vec<i32>) -> bool {
        let mut stack: Vec<i32> = Vec::new();
        let mut third = i32::MIN;

        for &num in nums.iter().rev() {
            if num < third {
                return true;
            }

            while let Some(&top) = stack.last() {
                if num <= top {
                    break;
                }
                third = top;
                stack.pop();
            }
            stack.push(num);
        }

        false
    }
}

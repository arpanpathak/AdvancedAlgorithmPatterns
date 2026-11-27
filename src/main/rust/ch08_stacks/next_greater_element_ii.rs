impl Solution {
    /// @param nums circular array
    /// @return     next greater element for each index, -1 if none
    pub fn next_greater_elements(nums: Vec<i32>) -> Vec<i32> {
        let n = nums.len();
        let mut result = vec![-1; n];
        let mut stack: Vec<usize> = Vec::new();

        for i in 0..2 * n {
            let cur = nums[i % n];

            while let Some(&idx) = stack.last() {
                if nums[idx] >= cur {
                    break;
                }
                result[idx] = cur;
                stack.pop();
            }
            if i < n {
                stack.push(i); // push only first-pass indices
            }
        }

        result
    }
}

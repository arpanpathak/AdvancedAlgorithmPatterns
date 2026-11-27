impl Solution {
    /// @param nums input array
    /// @return     min operations (each decrements a subarray by 1)
    pub fn minimum_operations(nums: Vec<i32>) -> i32 {
        let mut stack: Vec<i32> = Vec::new();
        let mut result = 0;

        for a in nums {
            while let Some(&top) = stack.last() {
                if top <= a {
                    break;
                }
                stack.pop();
                let prev = stack.last().map_or(0, |&v| v);
                result += top - prev;
            }
            if stack.last().map_or(true, |&top| top < a) {
                stack.push(a);
            }
        }

        while let Some(top) = stack.pop() {
            let prev = stack.last().map_or(0, |&v| v);
            result += top - prev;
        }

        result
    }
}

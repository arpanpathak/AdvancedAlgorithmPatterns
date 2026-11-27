impl Solution {
    /// @param numbers the 1-indexed sorted array
    /// @param target  the sum to find
    /// @return        the 1-based indices [i, j] of the two numbers, or empty if none
    pub fn two_sum(numbers: Vec<i32>, target: i32) -> Vec<i32> {
        let (mut start, mut end) = (0usize, numbers.len() - 1);

        while start < end {
            let sum = numbers[start] + numbers[end];
            if sum == target {
                return vec![start as i32 + 1, end as i32 + 1];
            }
            if sum < target {
                start += 1;
            } else {
                end -= 1;
            }
        }
        vec![]
    }
}

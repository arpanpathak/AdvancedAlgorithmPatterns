impl Solution {
    /// @param nums  sorted numbers
    /// @param lower lower bound
    /// @param upper upper bound
    /// @return      missing ranges
    pub fn find_missing_ranges(nums: Vec<i32>, lower: i32, upper: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut pointer = lower as i64;

        for &num in &nums {
            if num as i64 > pointer {
                result.push(vec![pointer as i32, num - 1]);
            }
            pointer = num as i64 + 1;
        }

        if pointer <= upper as i64 {
            result.push(vec![pointer as i32, upper]);
        }

        result
    }
}

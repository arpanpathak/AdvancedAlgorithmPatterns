impl Solution {
    /// @param temperatures daily temperatures
    /// @return            days until a warmer day, 0 if none
    pub fn daily_temperatures(temperatures: Vec<i32>) -> Vec<i32> {
        let mut result = vec![0; temperatures.len()];
        let mut stack: Vec<usize> = Vec::new();     // indices of unresolved days

        for i in 0..temperatures.len() {
            while let Some(&idx) = stack.last() {
                if temperatures[i] <= temperatures[idx] { break; }
                result[idx] = (i - idx) as i32;     // first warmer day is i
                stack.pop();
            }
            stack.push(i);
        }

        result
    }
}

impl Solution {
    /// @param n input number
    /// @return  next number with the same digits, or -1
    pub fn next_greater_element(n: i32) -> i32 {
        let mut digits = n.to_string().into_bytes();

        let Some(i) = (0..digits.len().saturating_sub(1))
            .rposition(|k| digits[k] < digits[k + 1])
        else {
            return -1;
        };

        let j = (i + 1..digits.len())
            .rfind(|&k| digits[k] > digits[i])
            .unwrap_or(i + 1);

        digits.swap(i, j);
        digits[i + 1..].reverse();

        String::from_utf8(digits)
            .ok()
            .and_then(|s| s.parse::<i32>().ok())
            .unwrap_or(-1)
    }
}

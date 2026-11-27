impl Solution {
    /// @param num digit string (no leading zeros)
    /// @param k   how many digits to remove
    /// @return    smallest number obtainable after removing k digits
    pub fn remove_kdigits(num: String, k: i32) -> String {
        let mut remaining = k as usize;
        if remaining >= num.len() {
            return "0".to_string();
        }

        let mut stack: Vec<char> = Vec::with_capacity(num.len());

        for c in num.chars() {
            while remaining > 0 && stack.last().is_some_and(|&top| top > c) {
                stack.pop();
                remaining -= 1;
            }
            stack.push(c);
        }

        stack.truncate(stack.len().saturating_sub(remaining));

        let result: String = stack.into_iter().skip_while(|&c| c == '0').collect();
        if result.is_empty() { "0".to_string() } else { result }
    }
}

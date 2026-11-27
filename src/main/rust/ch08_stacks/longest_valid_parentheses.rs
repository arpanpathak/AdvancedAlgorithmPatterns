impl Solution {
    /// @param s parentheses string
    /// @return  length of the longest valid substring
    pub fn longest_valid_parentheses(s: String) -> i32 {
        let mut stack: Vec<i32> = vec![-1]; // base index before the first valid chain
        let mut max_len = 0;

        for (i, byte) in s.bytes().enumerate() {
            let idx = i as i32;
            if byte == b'(' {
                stack.push(idx);
                continue;
            }
            stack.pop();
            match stack.last() {
                Some(&base) => max_len = max_len.max(idx - base),
                None => stack.push(idx),
            }
        }

        max_len
    }
}

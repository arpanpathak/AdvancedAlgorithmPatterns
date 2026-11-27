impl Solution {
    /// @param s expression with + - * / (no parentheses)
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        let bytes = s.as_bytes();
        let (mut current, mut result, mut last) = (0i64, 0i64, 0i64);
        let mut op = b'+';

        for (i, &b) in bytes.iter().enumerate() {
            if b.is_ascii_digit() {
                current = current * 10 + (b - b'0') as i64;
            }
            if (!b.is_ascii_digit() && b != b' ') || i == bytes.len() - 1 {
                match op {
                    b'+' => { result += last; last = current; }
                    b'-' => { result += last; last = -current; }
                    b'*' => last *= current,
                    b'/' => last /= current, // Rust integer division truncates toward zero
                    _ => {}
                }
                op = b;
                current = 0;
            }
        }
        (result + last) as i32
    }
}

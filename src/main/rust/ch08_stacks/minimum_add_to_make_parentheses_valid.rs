impl Solution {
    /// @param s parentheses string
    /// @return  min insertions to make it valid
    pub fn min_add_to_make_valid(s: String) -> i32 {
        let (mut open, mut stray) = (0, 0);

        for ch in s.chars() {
            match ch {
                '(' => open += 1,
                ')' if open > 0 => open -= 1,
                ')' => stray += 1,
                _ => {}
            }
        }
        open + stray
    }
}

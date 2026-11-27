impl Solution {
    /// @param s input string
    /// @return  first repeated letter
    pub fn repeated_character(s: String) -> char {
        let mut bits: u32 = 0;

        for c in s.chars() {
            let bit = 1u32 << (c as u32 - 'a' as u32);

            if bits & bit != 0 { return c; }
            bits |= bit;
        }
        ' '
    }
}

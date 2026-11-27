use std::collections::HashMap;

impl Solution {
    /// @param s a valid Roman numeral
    /// @return  the integer value
    pub fn roman_to_int(s: String) -> i32 {
        let values: HashMap<char, i32> = [
            ('I', 1), ('V', 5), ('X', 10), ('L', 50),
            ('C', 100), ('D', 500), ('M', 1000),
        ].into_iter().collect();

        let mut total = 0;
        let mut prev = 0;

        for c in s.chars().rev() {       // right to left
            let cur = values[&c];
            if cur >= prev { total += cur; }   // normal: add
            else { total -= cur; }             // subtractive: subtract
            prev = cur;
        }

        total
    }
}

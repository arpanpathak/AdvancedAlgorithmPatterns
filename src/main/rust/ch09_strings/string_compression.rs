impl Solution {
    /// @param chars character array
    /// @return      compressed length (chars mutated in place)
    pub fn compress(chars: &mut Vec<char>) -> i32 {
        let mut write = 0;
        let mut i = 0;

        while i < chars.len() {
            let ch = chars[i];
            let mut count = 0;

            while i < chars.len() && chars[i] == ch {
                i += 1;
                count += 1;
            }

            chars[write] = ch;
            write += 1;
            if count > 1 {
                for d in count.to_string().chars() {
                    chars[write] = d;
                    write += 1;
                }
            }
        }
        write as i32
    }
}

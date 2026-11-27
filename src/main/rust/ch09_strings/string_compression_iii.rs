impl Solution {
    /// @param word input string
    /// @return     9-capped run-length encoding
    pub fn compressed_string(word: String) -> String {
        let bytes = word.as_bytes();
        let mut result = String::with_capacity(bytes.len() * 2);
        let mut i = 0;

        while i < bytes.len() {
            let ch = bytes[i];
            let mut count = 0u8;

            while i < bytes.len() && bytes[i] == ch && count < 9 {
                i += 1;
                count += 1;
            }

            result.push((b'0' + count) as char);
            result.push(ch as char);
        }

        result
    }
}

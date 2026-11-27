impl Solution {
    /// @param s encoded string
    /// @return  decoded string
    pub fn decode_string(s: String) -> String {
        let bytes = s.as_bytes();
        let mut i = 0;

        fn decode(bytes: &[u8], i: &mut usize) -> String {
            let mut result = String::new();

            while *i < bytes.len() && bytes[*i] != b']' {
                if !bytes[*i].is_ascii_digit() {
                    result.push(bytes[*i] as char);
                    *i += 1;
                    continue;
                }
                let mut k = 0;

                while *i < bytes.len() && bytes[*i].is_ascii_digit() {
                    k = k * 10 + (bytes[*i] - b'0') as usize;
                    *i += 1;
                }
                *i += 1; // skip '['
                let nested = decode(bytes, i);
                *i += 1; // skip ']'
                result.push_str(&nested.repeat(k));
            }

            result
        }

        decode(bytes, &mut i)
    }
}

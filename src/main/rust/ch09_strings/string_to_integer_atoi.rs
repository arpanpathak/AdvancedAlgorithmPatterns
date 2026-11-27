impl Solution {
    /// @param s input string
    /// @return  parsed integer (clamped)
    pub fn my_atoi(s: String) -> i32 {
        let bytes = s.as_bytes();
        let mut i = 0;

        while i < bytes.len() && bytes[i] == b' ' {
            i += 1;
        }

        let mut sign = 1;
        if i < bytes.len() && matches!(bytes[i], b'+' | b'-') {
            if bytes[i] == b'-' {
                sign = -1;
            }
            i += 1;
        }

        let mut number = 0i32;

        while i < bytes.len() && bytes[i].is_ascii_digit() {
            let digit = (bytes[i] - b'0') as i32;
            if number > i32::MAX / 10 || (number == i32::MAX / 10 && digit > i32::MAX % 10) {
                return if sign == 1 { i32::MAX } else { i32::MIN };
            }
            number = number * 10 + digit;
            i += 1;
        }
        sign * number
    }
}

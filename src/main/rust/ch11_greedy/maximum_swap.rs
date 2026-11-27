impl Solution {
    /// @param num input number
    /// @return    max after one swap
    pub fn maximum_swap(num: i32) -> i32 {
        let mut digits = num.to_string().into_bytes();
        let mut last = [None; 10];

        for (i, &b) in digits.iter().enumerate() {
            last[(b - b'0') as usize] = Some(i);
        }

        for i in 0..digits.len() {
            let curr = (digits[i] - b'0') as usize;

            for d in ((curr + 1)..=9).rev() {
                if let Some(j) = last[d].filter(|&j| j > i) {
                    digits.swap(i, j);
                    return String::from_utf8(digits)
                        .ok()
                        .and_then(|s| s.parse().ok())
                        .unwrap_or(num);
                }
            }
        }

        num
    }
}

use std::collections::HashMap;

impl Solution {
    /// @param s source string
    /// @param t target characters
    /// @return  minimum window of s containing all of t
    pub fn min_window(s: String, t: String) -> String {
        let (sb, tb) = (s.as_bytes(), t.as_bytes());
        if sb.len() < tb.len() {
            return String::new();
        }

        let mut target: HashMap<u8, i32> = HashMap::new();

        for &b in tb {
            *target.entry(b).or_insert(0) += 1;
        }

        let mut window: HashMap<u8, i32> = HashMap::new();
        let (mut left, mut formed) = (0usize, 0usize);
        let mut best: Option<(usize, usize)> = None;

        for (right, &c) in sb.iter().enumerate() {
            let entry = window.entry(c).or_insert(0);
            *entry += 1;
            if target.get(&c).is_some_and(|&req| *entry == req) {
                formed += 1;
            }

            while formed == target.len() {
                if best.map_or(true, |(l, r)| right - left < r - l) {
                    best = Some((left, right));
                }
                let out = sb[left];
                if let Some(count) = window.get_mut(&out) {
                    if target.get(&out).is_some_and(|&req| *count == req) {
                        formed -= 1;
                    }
                    *count -= 1;
                }
                left += 1;
            }
        }

        best.map_or_else(String::new, |(l, r)| s[l..=r].to_string())
    }
}

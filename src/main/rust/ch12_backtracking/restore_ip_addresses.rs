impl Solution {
    /// @param s digit string
    /// @return  all valid IP addresses obtainable by inserting dots
    pub fn restore_ip_addresses(s: String) -> Vec<String> {
        let mut result = Vec::new();
        let mut path: Vec<&str> = Vec::new();

        fn dfs<'a>(i: usize, s: &'a str, path: &mut Vec<&'a str>, result: &mut Vec<String>) {
            if path.len() == 4 {                     // four segments placed
                if i == s.len() {                    // ...and all digits used: complete
                    result.push(path.join("."));
                }

                return;                              // 4 segments but digits remain: prune
            }

            for len in 1..=3 {
                if i + len > s.len() { continue; }
                let seg = &s[i..i + len];
                if (seg.len() > 1 && seg.starts_with('0')) || seg.parse::<i32>().unwrap() > 255 {
                    continue;                        // leading zero or out of range
                }
                path.push(seg);
                dfs(i + len, s, path, result);
                path.pop();                          // undo
            }
        }

        dfs(0, &s, &mut path, &mut result);
        result
    }
}

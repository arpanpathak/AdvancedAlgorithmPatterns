use std::collections::HashSet;

impl Solution {
    /// @param source source string
    /// @param target target string
    /// @return       min subsequence copies or -1
    pub fn shortest_way(source: String, target: String) -> i32 {
        let s: Vec<char> = source.chars().collect();
        let t: Vec<char> = target.chars().collect();
        let chars: HashSet<char> = s.iter().map(|&x| x).collect();

        if t.iter().any(|c| !chars.contains(c)) {
            return -1;
        }

        let mut count = 0;
        let mut ti = 0;

        while ti < t.len() {
            count += 1;
            let mut si = 0;

            while ti < t.len() && si < s.len() {
                if s[si] == t[ti] {
                    ti += 1;
                }
                si += 1;
            }
        }

        count
    }
}

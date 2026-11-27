impl Solution {
    /// @param strs array of strings
    /// @return     longest prefix shared by all of them, "" if none
    pub fn longest_common_prefix(strs: Vec<String>) -> String {
        let Some(first) = strs.first() else {
            return String::new();
        };

        for (i, &c) in first.as_bytes().iter().enumerate() {
            if strs[1..].iter().any(|w| w.as_bytes().get(i) != Some(&c)) {
                return first[..i].to_string();
            }
        }

        first.clone()
    }
}

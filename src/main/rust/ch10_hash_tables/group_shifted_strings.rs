use std::collections::HashMap;

impl Solution {
    /// @param strings input strings
    /// @return        groups of shift-equivalent strings
    pub fn group_strings(strings: Vec<String>) -> Vec<Vec<String>> {
        let mut groups: HashMap<Vec<i32>, Vec<String>> = HashMap::new();

        for s in strings {
            let bytes = s.as_bytes();
            let gaps: Vec<i32> = (1..bytes.len())
                .map(|i| ((bytes[i] as i32 - bytes[i - 1] as i32) % 26 + 26) % 26)
                .collect();
            groups.entry(gaps).or_default().push(s);
        }

        groups.into_values().collect()
    }
}

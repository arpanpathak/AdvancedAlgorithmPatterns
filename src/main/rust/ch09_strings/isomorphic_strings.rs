use std::collections::HashMap;

impl Solution {
    /// @param s first string
    /// @param t second string
    /// @return  true iff the strings have identical substitution patterns
    pub fn is_isomorphic(s: String, t: String) -> bool {
        fn encode(x: &str) -> Vec<usize> {
            let mut first = HashMap::new();
            x.chars()
                .map(|c| {
                    let next = first.len();
                    *first.entry(c).or_insert(next)
                })
                .collect()
        }
        encode(&s) == encode(&t)
    }
}

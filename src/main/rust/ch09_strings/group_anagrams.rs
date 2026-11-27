use std::collections::HashMap;

impl Solution {
    /// @param strs array of words
    /// @return     words grouped by anagram class
    pub fn group_anagrams(strs: Vec<String>) -> Vec<Vec<String>> {
        let mut buckets: HashMap<[i32; 26], Vec<String>> = HashMap::new();

        for word in strs {
            let mut count = [0i32; 26];

            for b in word.bytes() {
                count[(b - b'a') as usize] += 1;
            }
            buckets.entry(count).or_default().push(word);
        }

        buckets.into_values().collect()
    }
}

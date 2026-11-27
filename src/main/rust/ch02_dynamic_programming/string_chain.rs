use std::collections::HashMap;

impl Solution {
    /// @param words input words
    /// @return      longest chain length
    pub fn longest_str_chain(mut words: Vec<String>) -> i32 {
        words.sort_by_key(String::len);
        let mut dp: HashMap<String, i32> = HashMap::new();
        let mut best = 1;

        for word in words {
            let chars: Vec<char> = word.chars().collect();
            let cur = (0..chars.len())
                .map(|i| {
                    let prev: String = chars[..i].iter().chain(&chars[i + 1..]).collect();
                    dp.get(&prev).map_or(0, |&v| v) + 1
                })
                .max()
                .unwrap_or(1);

            dp.insert(word, cur);
            best = best.max(cur);
        }

        best
    }
}

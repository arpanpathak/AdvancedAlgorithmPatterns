impl Solution {
    /// @param sentence input sentence
    /// @return         goat-latin transform
    pub fn to_goat_latin(sentence: String) -> String {
        let is_vowel = |c: char| matches!(c.to_ascii_lowercase(), 'a' | 'e' | 'i' | 'o' | 'u');

        sentence
            .split_whitespace()
            .enumerate()
            .map(|(i, word)| {
                let mut chars = word.chars();
                let mut out = match chars.next() {
                    Some(first) if is_vowel(first) => word.to_string(),
                    Some(first) => format!("{}{}", chars.as_str(), first),
                    None => String::new(),
                };
                out.push_str("ma");
                out.push_str(&"a".repeat(i + 1));
                out
            })
            .collect::<Vec<_>>()
            .join(" ")
    }
}

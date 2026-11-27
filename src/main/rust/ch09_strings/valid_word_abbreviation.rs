impl Solution {
    /// @param word full word
    /// @param abbr abbreviation
    /// @return     true iff valid
    pub fn valid_word_abbreviation(word: String, abbr: String) -> bool {
        let w: Vec<char> = word.chars().collect();
        let a: Vec<char> = abbr.chars().collect();
        let (mut i, mut j) = (0, 0);

        while i < w.len() && j < a.len() {
            if a[j].is_ascii_digit() {
                if a[j] == '0' { return false; }

                let mut count = 0;

                while j < a.len() && a[j].is_ascii_digit() {
                    count = count * 10 + a[j] as i32 - '0' as i32;
                    j += 1;
                }
                i += count as usize;
            } else {
                if w[i] != a[j] { return false; }
                i += 1;
                j += 1;
            }
        }
        i == w.len() && j == a.len()
    }
}

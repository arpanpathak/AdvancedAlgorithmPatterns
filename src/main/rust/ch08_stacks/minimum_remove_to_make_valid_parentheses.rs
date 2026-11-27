use std::collections::HashSet;

impl Solution {
    /// @param s input string
    /// @return  minimal-removal valid string
    pub fn min_remove_to_make_valid(s: String) -> String {
        let chars: Vec<char> = s.chars().collect();
        let mut stack: Vec<usize> = Vec::new();
        let mut remove: HashSet<usize> = HashSet::new();

        for (i, &ch) in chars.iter().enumerate() {
            match ch {
                '(' => stack.push(i),
                ')' if stack.pop().is_none() => {
                    remove.insert(i);
                }
                _ => {}
            }
        }
        remove.extend(stack); // unmatched opens

        chars
            .into_iter()
            .enumerate()
            .filter(|(i, _)| !remove.contains(i))
            .map(|(_, ch)| ch)
            .collect()
    }
}

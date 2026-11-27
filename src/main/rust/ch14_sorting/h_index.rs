impl Solution {
    /// @param citations citations[i] = citation count of paper i
    /// @return         the h-index
    pub fn h_index(mut citations: Vec<i32>) -> i32 {
        citations.sort_unstable_by(|a, b| b.cmp(a));

        citations
            .iter()
            .enumerate()
            .find(|&(i, &c)| c < (i + 1) as i32)
            .map_or(citations.len(), |(i, _)| i) as i32
    }
}

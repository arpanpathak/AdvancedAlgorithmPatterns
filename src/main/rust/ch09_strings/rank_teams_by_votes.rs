use std::collections::HashMap;

impl Solution {
    /// @param votes ranked votes
    /// @return      final team order
    pub fn rank_teams(votes: Vec<String>) -> String {
        let n = votes[0].len();
        let mut counts: HashMap<char, Vec<i32>> = HashMap::new();

        for vote in &votes {
            for (i, ch) in vote.chars().enumerate() {
                counts.entry(ch).or_insert_with(|| vec![0; n])[i] += 1;
            }
        }

        let mut teams: Vec<char> = counts.keys().map(|&k| k).collect();
        teams.sort_by(|a, b| counts[b].cmp(&counts[a]).then_with(|| a.cmp(b)));

        teams.into_iter().collect()
    }
}

impl Solution {
    /// @param s 'a'/'b' string
    /// @return  min deletions
    pub fn minimum_deletions(s: String) -> i32 {
        let (mut deletions, mut b_count) = (0, 0);

        for b in s.bytes() {
            if b == b'b' {
                b_count += 1;
            } else {
                deletions = (deletions + 1).min(b_count);
            }
        }

        deletions
    }
}

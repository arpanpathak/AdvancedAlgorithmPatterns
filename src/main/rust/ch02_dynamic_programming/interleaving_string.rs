use std::collections::HashMap;

impl Solution {
    /// @param s1 first source string
    /// @param s2 second source string
    /// @param s3 target interleaved string
    /// @return   true iff s3 interleaves s1 and s2
    pub fn is_interleave(s1: String, s2: String, s3: String) -> bool {
        if s1.len() + s2.len() != s3.len() {
            return false;
        }

        let (b1, b2, b3) = (s1.as_bytes(), s2.as_bytes(), s3.as_bytes());
        let mut memo = HashMap::new();

        fn dfs(
            b1: &[u8],
            b2: &[u8],
            b3: &[u8],
            i: usize,
            j: usize,
            memo: &mut HashMap<(usize, usize), bool>,
        ) -> bool {
            if i == b1.len() && j == b2.len() {
                return true;
            }
            if let Some(&cached) = memo.get(&(i, j)) {
                return cached;
            }

            let k = i + j;
            let ok = (i < b1.len() && b1[i] == b3[k] && dfs(b1, b2, b3, i + 1, j, memo))
                || (j < b2.len() && b2[j] == b3[k] && dfs(b1, b2, b3, i, j + 1, memo));
            memo.insert((i, j), ok);
            ok
        }

        dfs(b1, b2, b3, 0, 0, &mut memo)
    }
}

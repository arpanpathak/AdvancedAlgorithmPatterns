impl Solution {
    /// @param s input string
    /// @return  all partitions of s into palindromic substrings
    pub fn partition(s: String) -> Vec<Vec<String>> {
        let bytes = s.as_bytes();
        let mut result = Vec::new();
        let mut path = Vec::new();

        fn is_palindrome(bytes: &[u8], mut l: usize, mut r: usize) -> bool {
            while l < r {
                if bytes[l] != bytes[r] { return false; }
                l += 1; r -= 1;
            }

            true
        }

        fn dfs(start: usize, bytes: &[u8], path: &mut Vec<String>, result: &mut Vec<Vec<String>>) {
            if start == bytes.len() {            // every character consumed: complete
                result.push(path.clone());
                return;
            }

            for end in start..bytes.len() {
                if is_palindrome(bytes, start, end) {   // only extend with palindromic pieces
                    path.push(String::from_utf8(bytes[start..=end].to_vec()).unwrap());
                    dfs(end + 1, bytes, path, result);
                    path.pop();                  // undo
                }
            }
        }

        dfs(0, bytes, &mut path, &mut result);
        result
    }
}

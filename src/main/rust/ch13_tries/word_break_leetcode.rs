// LeetCode Rust Signature
impl Solution {
    pub fn word_break(s: String, word_dict: Vec<String>) -> bool {
        let mut nodes = vec![([None::<usize>; 26], false)];

        for word in &word_dict {
            let mut curr = 0;

            for b in word.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], false));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
            }
            nodes[curr].1 = true;
        }

        fn dfs(
            start: usize,
            bytes: &[u8],
            nodes: &[([Option<usize>; 26], bool)],
            memo: &mut [Option<bool>],
        ) -> bool {
            if start == bytes.len() {
                return true;
            }
            if let Some(cached) = memo[start] {
                return cached;
            }

            let mut curr = 0;

            for j in start..bytes.len() {
                let Some(next) = nodes[curr].0[(bytes[j] - b'a') as usize] else {
                    break;
                };
                curr = next;
                if nodes[curr].1 && dfs(j + 1, bytes, nodes, memo) {
                    memo[start] = Some(true);
                    return true;
                }
            }
            memo[start] = Some(false);
            false
        }

        let mut memo = vec![None; s.len() + 1];
        dfs(0, s.as_bytes(), &nodes, &mut memo)
    }
}

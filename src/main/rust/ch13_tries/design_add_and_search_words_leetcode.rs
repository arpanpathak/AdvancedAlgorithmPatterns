// LeetCode Rust Signature
struct WordDictionary {
    nodes: Vec<([Option<usize>; 26], bool)>,
}

impl WordDictionary {
    fn new() -> Self {
        Self { nodes: vec![([None; 26], false)] }
    }

    fn add_word(&mut self, word: String) {
        let mut curr = 0;

        for b in word.bytes() {
            let slot = (b - b'a') as usize;
            if let Some(next) = self.nodes[curr].0[slot] {
                curr = next;
            } else {
                let next = self.nodes.len();
                self.nodes.push(([None; 26], false));
                self.nodes[curr].0[slot] = Some(next);
                curr = next;
            }
        }
        self.nodes[curr].1 = true;
    }

    fn search(&self, word: String) -> bool {
        fn dfs(pattern: &[u8], node: usize, nodes: &[([Option<usize>; 26], bool)]) -> bool {
            let Some((&first, rest)) = pattern.split_first() else {
                return nodes[node].1;
            };
            if first == b'.' {
                return nodes[node].0.iter().flatten().any(|&c| dfs(rest, c, nodes));
            }
            nodes[node].0[(first - b'a') as usize].is_some_and(|c| dfs(rest, c, nodes))
        }
        dfs(word.as_bytes(), 0, &self.nodes)
    }
}

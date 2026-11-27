// LeetCode Rust Signature
struct Trie {
    nodes: Vec<([Option<usize>; 26], bool)>,
}

impl Trie {
    fn new() -> Self {
        Self { nodes: vec![([None; 26], false)] }
    }

    fn insert(&mut self, word: String) {
        let mut curr = 0;

        for b in word.bytes() {
            let i = (b - b'a') as usize;
            if let Some(next) = self.nodes[curr].0[i] {
                curr = next;
            } else {
                let next = self.nodes.len();
                self.nodes.push(([None; 26], false));
                self.nodes[curr].0[i] = Some(next);
                curr = next;
            }
        }
        self.nodes[curr].1 = true;
    }

    fn search(&self, word: String) -> bool {
        self.walk(&word).is_some_and(|i| self.nodes[i].1)
    }

    fn starts_with(&self, prefix: String) -> bool {
        self.walk(&prefix).is_some()
    }

    fn walk(&self, s: &str) -> Option<usize> {
        let mut curr = 0;

        for b in s.bytes() {
            curr = self.nodes[curr].0[(b - b'a') as usize]?;
        }
        Some(curr)
    }
}

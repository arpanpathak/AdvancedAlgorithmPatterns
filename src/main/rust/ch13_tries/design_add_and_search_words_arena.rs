// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    is_end: bool,
}

pub struct WordDictionary {
    nodes: Vec<Node>,
}

impl WordDictionary {
    pub fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    pub fn add_word(&mut self, word: &str) {
        let mut current: NodeIndex = 0;

        for b in word.bytes() {
            let slot = (b - b'a') as usize;
            current = match self.nodes[current].children[slot] {
                Some(next) => next,
                None => {
                    let next = self.nodes.len();
                    self.nodes.push(Node::default());
                    self.nodes[current].children[slot] = Some(next);
                    next
                }
            };
        }
        self.nodes[current].is_end = true;
    }

    pub fn search(&self, pattern: &str) -> bool {
        self.dfs(pattern.as_bytes(), 0)
    }

    fn dfs(&self, pattern: &[u8], node: NodeIndex) -> bool {
        let Some((&first, rest)) = pattern.split_first() else {
            return self.nodes[node].is_end;
        };

        if first == b'.' {
            return self.nodes[node]
                .children
                .iter()
                .flatten()
                .any(|&child| self.dfs(rest, child));
        }

        let slot = (first - b'a') as usize;
        self.nodes[node].children[slot].is_some_and(|child| self.dfs(rest, child))
    }
}

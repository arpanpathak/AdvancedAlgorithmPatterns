// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    prefix_count: i32,
}

struct PrefixTrie {
    nodes: Vec<Node>,
}

impl PrefixTrie {
    fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    fn insert(&mut self, word: &str) {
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
            self.nodes[current].prefix_count += 1;
        }
    }

    fn count_prefix(&self, prefix: &str) -> i32 {
        let mut current: NodeIndex = 0;

        for b in prefix.bytes() {
            let slot = (b - b'a') as usize;
            let Some(next) = self.nodes[current].children[slot] else {
                return 0;
            };
            current = next;
        }
        self.nodes[current].prefix_count
    }
}

pub fn prefix_count(words: &[&str], prefix: &str) -> i32 {
    let mut trie = PrefixTrie::new();

    for word in words {
        trie.insert(word);
    }

    trie.count_prefix(prefix)
}

// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    end_of_word: bool,
}

struct Trie {
    nodes: Vec<Node>,
}

impl Trie {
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
        }
        self.nodes[current].end_of_word = true;
    }

    fn can_segment(&self, start: usize, bytes: &[u8], memo: &mut [Option<bool>]) -> bool {
        if start == bytes.len() {
            return true;
        }
        if let Some(cached) = memo[start] {
            return cached;
        }

        let mut current: NodeIndex = 0;

        for j in start..bytes.len() {
            let slot = (bytes[j] - b'a') as usize;
            let Some(next) = self.nodes[current].children[slot] else {
                break;
            };
            current = next;

            if self.nodes[current].end_of_word && self.can_segment(j + 1, bytes, memo) {
                memo[start] = Some(true);
                return true;
            }
        }

        memo[start] = Some(false);
        false
    }
}

pub fn word_break(s: &str, word_dict: &[&str]) -> bool {
    let mut trie = Trie::new();

    for word in word_dict {
        trie.insert(word);
    }

    let mut memo = vec![None; s.len() + 1];
    trie.can_segment(0, s.as_bytes(), &mut memo)
}

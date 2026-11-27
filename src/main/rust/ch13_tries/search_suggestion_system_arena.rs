// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    is_word: bool,
}

struct SuggestionTrie {
    nodes: Vec<Node>,
}

impl SuggestionTrie {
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
        self.nodes[current].is_word = true;
    }

    fn step(&self, node: NodeIndex, b: u8) -> Option<NodeIndex> {
        self.nodes[node].children[(b - b'a') as usize]
    }

    fn collect_top(&self, node: NodeIndex, buf: &mut String, limit: usize, out: &mut Vec<String>) {
        if out.len() == limit {
            return;
        }
        if self.nodes[node].is_word {
            out.push(buf.clone());
        }

        for (slot, &child) in self.nodes[node].children.iter().enumerate() {
            let Some(next) = child else { continue };
            buf.push((b'a' + slot as u8) as char);
            self.collect_top(next, buf, limit, out);
            buf.pop();
            if out.len() == limit {
                return;
            }
        }
    }
}

pub fn suggested_products(products: &[&str], search_word: &str) -> Vec<Vec<String>> {
    let mut trie = SuggestionTrie::new();

    for product in products {
        trie.insert(product);
    }

    let mut result = Vec::with_capacity(search_word.len());
    let mut current: Option<NodeIndex> = Some(0);
    let mut prefix = String::new();

    for b in search_word.bytes() {
        prefix.push(b as char);
        current = current.and_then(|node| trie.step(node, b));

        let Some(node) = current else {
            result.push(Vec::new());
            continue;
        };

        let mut matches = Vec::with_capacity(3);
        trie.collect_top(node, &mut prefix, 3, &mut matches);
        result.push(matches);
    }

    result
}

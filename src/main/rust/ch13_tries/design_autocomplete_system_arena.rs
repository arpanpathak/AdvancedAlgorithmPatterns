// Idiomatic Rust (Arena / Simplified)
use std::collections::BTreeMap;

type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: BTreeMap<char, NodeIndex>,
    hotness: i32,
    is_sentence: bool,
}

pub struct AutocompleteArena {
    nodes: Vec<TrieNode>,
    prefix: String,
    cursor: Option<NodeIndex>,
}

impl AutocompleteArena {
    pub fn new(sentences: &[&str], times: &[i32]) -> Self {
        let mut sys = Self {
            nodes: vec![TrieNode::default()],
            prefix: String::new(),
            cursor: Some(0),
        };

        for (&sentence, &hotness) in sentences.iter().zip(times.iter()) {
            sys.append(sentence, hotness);
        }

        sys
    }

    fn append(&mut self, word: &str, hotness: i32) {
        let mut current: NodeIndex = 0;

        for ch in word.chars() {
            current = match self.nodes[current].children.get(&ch).map(|&v| v) {
                Some(next) => next,
                None => {
                    let next = self.nodes.len();
                    self.nodes.push(TrieNode::default());
                    self.nodes[current].children.insert(ch, next);
                    next
                }
            };
        }
        self.nodes[current].hotness += hotness;
        self.nodes[current].is_sentence = true;
    }

    fn collect(&self, node: NodeIndex, buf: &mut String, out: &mut Vec<(String, i32)>) {
        if self.nodes[node].is_sentence {
            out.push((buf.clone(), self.nodes[node].hotness));
        }

        for (&ch, &child) in &self.nodes[node].children {
            buf.push(ch);
            self.collect(child, buf, out);
            buf.pop();
        }
    }

    pub fn input(&mut self, c: char) -> Vec<String> {
        if c == '#' {
            let committed = std::mem::take(&mut self.prefix);
            self.append(&committed, 1);
            self.cursor = Some(0);
            return Vec::new();
        }

        self.prefix.push(c);
        self.cursor = self.cursor.and_then(|node| self.nodes[node].children.get(&c).map(|&v| v));

        let Some(node) = self.cursor else {
            return Vec::new();
        };

        let mut candidates = Vec::new();
        let mut buf = self.prefix.clone();
        self.collect(node, &mut buf, &mut candidates);
        candidates.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        candidates.into_iter().take(3).map(|(s, _)| s).collect()
    }
}

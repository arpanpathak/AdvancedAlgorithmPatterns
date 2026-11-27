// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    word_indices: Vec<usize>,
}

struct WordSquareTrie {
    nodes: Vec<Node>,
}

impl WordSquareTrie {
    fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    fn insert(&mut self, word: &str, word_idx: usize) {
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
            self.nodes[current].word_indices.push(word_idx);
        }
    }

    fn candidates(&self, square: &[usize], words: &[&str]) -> Option<&[usize]> {
        let col = square.len();
        let mut current: NodeIndex = 0;

        for &row_idx in square {
            let slot = (words[row_idx].as_bytes()[col] - b'a') as usize;
            current = self.nodes[current].children[slot]?;
        }
        Some(&self.nodes[current].word_indices)
    }
}

pub fn word_squares(words: &[&str]) -> Vec<Vec<String>> {
    if words.is_empty() {
        return Vec::new();
    }

    let n = words[0].len();
    let mut trie = WordSquareTrie::new();

    for (idx, word) in words.iter().enumerate() {
        trie.insert(word, idx);
    }

    fn backtrack(
        square: &mut Vec<usize>,
        words: &[&str],
        n: usize,
        trie: &WordSquareTrie,
        result: &mut Vec<Vec<String>>,
    ) {
        if square.len() == n {
            result.push(square.iter().map(|&i| words[i].to_string()).collect());
            return;
        }

        let Some(candidates) = trie.candidates(square, words) else {
            return;
        };

        for &idx in candidates {
            square.push(idx);
            backtrack(square, words, n, trie, result);
            square.pop();
        }
    }

    let mut result = Vec::new();
    let mut square = Vec::with_capacity(n);

    for idx in 0..words.len() {
        square.push(idx);
        backtrack(&mut square, words, n, &trie, &mut result);
        square.pop();
    }

    result
}

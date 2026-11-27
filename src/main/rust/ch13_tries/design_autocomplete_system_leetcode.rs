// LeetCode Rust Signature
use std::collections::BTreeMap;

struct AutocompleteSystem {
    nodes: Vec<BTreeMap<char, usize>>,
    ends: Vec<(i32, bool)>,
    prefix: String,
}

impl AutocompleteSystem {
    fn new(sentences: Vec<String>, times: Vec<i32>) -> Self {
        let mut sys = AutocompleteSystem {
            nodes: vec![BTreeMap::new()],
            ends: vec![(0, false)],
            prefix: String::new(),
        };

        for (s, t) in sentences.into_iter().zip(times) {
            sys.append(&s, t);
        }

        sys
    }

    fn append(&mut self, word: &str, hotness: i32) {
        let mut id = 0usize;

        for c in word.chars() {
            if !self.nodes[id].contains_key(&c) {
                let next = self.nodes.len();
                self.nodes[id].insert(c, next);
                self.nodes.push(BTreeMap::new());
                self.ends.push((0, false));
            }
            id = self.nodes[id][&c];
        }
        self.ends[id].0 += hotness;
        self.ends[id].1 = true;
    }

    fn collect(&self, id: usize, buf: &mut String, out: &mut Vec<(String, i32)>) {
        let (h, is_sentence) = self.ends[id];
        if is_sentence {
            out.push((buf.clone(), h));
        }

        for (&c, &child) in &self.nodes[id] {
            buf.push(c);
            self.collect(child, buf, out);
            buf.pop();
        }
    }

    fn input(&mut self, c: char) -> Vec<String> {
        if c == '#' {
            let s = std::mem::take(&mut self.prefix);
            self.append(&s, 1);
            return Vec::new();
        }

        self.prefix.push(c);
        let mut id = 0usize;

        for ch in self.prefix.chars() {
            match self.nodes[id].get(&ch) {
                Some(&next) => id = next,
                None => return Vec::new(),
            }
        }

        let mut candidates = Vec::new();
        let mut buf = self.prefix.clone();
        self.collect(id, &mut buf, &mut candidates);
        candidates.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        candidates.into_iter().take(3).map(|(s, _)| s).collect()
    }
}

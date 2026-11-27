// LeetCode Rust Signature
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    freq: usize,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

#[derive(Default, Clone, Copy)]
struct Bucket {
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
}

struct LFUCache {
    map: HashMap<i32, NodeIndex>,
    buckets: HashMap<usize, Bucket>,
    nodes: Vec<Node>,
    min_freq: usize,
    capacity: usize,
}

impl LFUCache {
    fn new(capacity: i32) -> Self {
        let cap = capacity.max(0) as usize;
        Self {
            map: HashMap::with_capacity(cap),
            buckets: HashMap::new(),
            nodes: Vec::with_capacity(cap),
            min_freq: 0,
            capacity: cap,
        }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&index) = self.map.get(&key) else { return -1 };
        self.promote(index);
        self.nodes[index].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.promote(index);
            return;
        }

        let node = Node { key, value, freq: 1, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(victim) = self.buckets.get(&self.min_freq).and_then(|b| b.tail) else { return };
            self.detach(self.min_freq, victim);
            self.map.remove(&self.nodes[victim].key);
            self.nodes[victim] = node;
            victim
        };

        self.map.insert(key, index);
        self.min_freq = 1;
        self.push_front(1, index);
    }

    fn promote(&mut self, index: NodeIndex) {
        let f = self.nodes[index].freq;
        self.detach(f, index);
        if f == self.min_freq && self.buckets.get(&f).and_then(|b| b.head).is_none() {
            self.min_freq += 1;
        }
        self.nodes[index].freq = f + 1;
        self.push_front(f + 1, index);
    }

    fn detach(&mut self, freq: usize, index: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[index];
        let bucket = self.buckets.entry(freq).or_default();
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => bucket.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => bucket.tail = prev,
        }
    }

    fn push_front(&mut self, freq: usize, index: NodeIndex) {
        let bucket = self.buckets.entry(freq).or_default();
        let old_head = bucket.head;
        self.nodes[index].prev = None;
        self.nodes[index].next = old_head;
        if let Some(h) = old_head {
            self.nodes[h].prev = Some(index);
        }
        bucket.head = Some(index);
        bucket.tail.get_or_insert(index);
    }
}

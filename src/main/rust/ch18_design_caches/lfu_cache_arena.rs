// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;
use std::hash::Hash;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    freq: usize,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

#[derive(Default, Clone, Copy)]
struct Bucket {
    head: Option<NodeIndex>, // most recently used in this frequency tier
    tail: Option<NodeIndex>, // least recently used in this frequency tier
}

struct LfuCache<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    buckets: HashMap<usize, Bucket>,
    nodes: Vec<Node<Key, Value>>,
    min_freq: usize,
    capacity: usize,
}

impl<Key, Value> LfuCache<Key, Value>
where
    Key: Hash + Clone + Eq,
{
    fn with_capacity(capacity: usize) -> Self {
        Self {
            map: HashMap::with_capacity(capacity),
            buckets: HashMap::new(),
            nodes: Vec::with_capacity(capacity),
            min_freq: 0,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<&Value> {
        let index = *self.map.get(key)?;
        self.promote(index);
        Some(&self.nodes[index].value)
    }

    fn put(&mut self, key: Key, value: Value) {
        if self.capacity == 0 {
            return;
        }

        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.promote(index);
            return;
        }

        let node = Node { key: key.clone(), value, freq: 1, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(victim) = self.evict() else { return };
            self.nodes[victim] = node;
            victim
        };

        self.map.insert(key, index);
        self.min_freq = 1;
        self.push_front(1, index);
    }

    fn promote(&mut self, index: NodeIndex) {
        let old_freq = self.nodes[index].freq;
        self.detach(old_freq, index);
        if old_freq == self.min_freq && self.buckets.get(&old_freq).and_then(|b| b.head).is_none() {
            self.min_freq += 1;
        }
        self.nodes[index].freq = old_freq + 1;
        self.push_front(old_freq + 1, index);
    }

    fn evict(&mut self) -> Option<NodeIndex> {
        let victim = self.buckets.get(&self.min_freq)?.tail?;
        self.detach(self.min_freq, victim);
        self.map.remove(&self.nodes[victim].key);
        Some(victim)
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

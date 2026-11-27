// LeetCode Rust Signature
use std::collections::{hash_map::DefaultHasher, HashMap};
use std::hash::{Hash, Hasher};
use std::sync::Mutex;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct Shard {
    map: HashMap<i32, NodeIndex>,
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl Shard {
    fn new(capacity: usize) -> Self {
        Self { map: HashMap::with_capacity(capacity), nodes: Vec::with_capacity(capacity), head: None, tail: None, capacity }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&i) = self.map.get(&key) else { return -1 };
        self.detach(i);
        self.push_front(i);
        self.nodes[i].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if self.capacity == 0 { return; }
        if let Some(&i) = self.map.get(&key) {
            self.nodes[i].value = value;
            self.detach(i);
            self.push_front(i);
            return;
        }
        let node = Node { key, value, prev: None, next: None };
        let i = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(t) = self.tail else { return };
            self.detach(t);
            self.map.remove(&self.nodes[t].key);
            self.nodes[t] = node;
            t
        };
        self.map.insert(key, i);
        self.push_front(i);
    }

    fn detach(&mut self, i: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[i];
        match prev { Some(p) => self.nodes[p].next = next, None => self.head = next }
        match next { Some(n) => self.nodes[n].prev = prev, None => self.tail = prev }
    }

    fn push_front(&mut self, i: NodeIndex) {
        self.nodes[i].prev = None;
        self.nodes[i].next = self.head;
        if let Some(h) = self.head { self.nodes[h].prev = Some(i); }
        self.head = Some(i);
        self.tail.get_or_insert(i);
    }
}

struct ThreadSafeLruCache {
    shards: Vec<Mutex<Shard>>,
}

impl ThreadSafeLruCache {
    fn new(total_capacity: i32, shard_count: i32) -> Self {
        let total = total_capacity.max(0) as usize;
        let count = shard_count.max(1) as usize;
        let (base, rem) = (total / count, total % count);
        let shards = (0..count).map(|i| Mutex::new(Shard::new(base + usize::from(i < rem)))).collect();
        Self { shards }
    }

    fn shard_of(&self, key: i32) -> usize {
        let mut h = DefaultHasher::new();
        key.hash(&mut h);
        let v = h.finish();
        ((v ^ (v >> 16)) as usize) & (self.shards.len() - 1)
    }

    fn get(&self, key: i32) -> i32 {
        self.shards[self.shard_of(key)].lock().map(|mut s| s.get(key)).unwrap_or(-1)
    }

    fn put(&self, key: i32, value: i32) {
        if let Ok(mut s) = self.shards[self.shard_of(key)].lock() {
            s.put(key, value);
        }
    }
}

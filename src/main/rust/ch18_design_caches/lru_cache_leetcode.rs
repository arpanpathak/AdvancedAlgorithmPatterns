// LeetCode Rust Signature
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    key: i32,
    value: i32,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LRUCache {
    map: HashMap<i32, NodeIndex>,
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl LRUCache {
    fn new(capacity: i32) -> Self {
        let cap = capacity as usize;
        Self {
            map: HashMap::with_capacity(cap),
            nodes: Vec::with_capacity(cap),
            head: None,
            tail: None,
            capacity: cap,
        }
    }

    fn get(&mut self, key: i32) -> i32 {
        let Some(&index) = self.map.get(&key) else { return -1 };
        self.detach(index);
        self.push_front(index);
        self.nodes[index].value
    }

    fn put(&mut self, key: i32, value: i32) {
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key, value, prev: None, next: None };
        let index = if self.nodes.len() < self.capacity {
            self.nodes.push(node);
            self.nodes.len() - 1
        } else {
            let Some(tail) = self.tail else { return };
            self.detach(tail);
            self.map.remove(&self.nodes[tail].key);
            self.nodes[tail] = node;
            tail
        };

        self.map.insert(key, index);
        self.push_front(index);
    }

    fn detach(&mut self, index: NodeIndex) {
        let Node { prev, next, .. } = self.nodes[index];
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => self.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => self.tail = prev,
        }
    }

    fn push_front(&mut self, index: NodeIndex) {
        self.nodes[index].prev = None;
        self.nodes[index].next = self.head;
        if let Some(old_head) = self.head {
            self.nodes[old_head].prev = Some(index);
        }
        self.head = Some(index);
        self.tail.get_or_insert(index);
    }
}

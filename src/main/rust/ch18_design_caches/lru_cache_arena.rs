// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;
use std::hash::Hash;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LruCache<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    nodes: Vec<Node<Key, Value>>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl<Key, Value> LruCache<Key, Value>
where
    Key: Hash + Clone + Eq,
{
    fn with_capacity(capacity: usize) -> Self {
        assert!(capacity > 0, "Capacity must be greater than zero");
        Self {
            map: HashMap::with_capacity(capacity),
            nodes: Vec::with_capacity(capacity),
            head: None,
            tail: None,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<&Value> {
        let index = *self.map.get(key)?;
        self.detach(index);
        self.push_front(index);
        Some(&self.nodes[index].value)
    }

    fn put(&mut self, key: Key, value: Value) {
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key: key.clone(), value, prev: None, next: None };

        if self.nodes.len() < self.capacity {
            let index = self.nodes.len();
            self.nodes.push(node);
            self.map.insert(key, index);
            self.push_front(index);
            return;
        }

        let Some(index) = self.evict() else { return };
        self.nodes[index] = node;
        self.map.insert(key, index);
        self.push_front(index);
    }

    fn evict(&mut self) -> Option<NodeIndex> {
        let tail = self.tail?;
        self.detach(tail);
        self.map.remove(&self.nodes[tail].key);
        Some(tail)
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

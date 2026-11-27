// Idiomatic Rust (Arena / Simplified)
use std::collections::{hash_map::DefaultHasher, HashMap};
use std::hash::{Hash, Hasher};
use std::sync::Mutex;

type NodeIndex = usize;

struct Node<Key, Value> {
    key: Key,
    value: Value,
    prev: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct LruShard<Key, Value> {
    map: HashMap<Key, NodeIndex>,
    nodes: Vec<Node<Key, Value>>,
    head: Option<NodeIndex>,
    tail: Option<NodeIndex>,
    capacity: usize,
}

impl<Key, Value> LruShard<Key, Value>
where
    Key: Hash + Eq + Clone,
    Value: Clone,
{
    fn with_capacity(capacity: usize) -> Self {
        Self {
            map: HashMap::with_capacity(capacity),
            nodes: Vec::with_capacity(capacity),
            head: None,
            tail: None,
            capacity,
        }
    }

    fn get(&mut self, key: &Key) -> Option<Value> {
        let index = *self.map.get(key)?;
        self.detach(index);
        self.push_front(index);
        Some(self.nodes[index].value.clone())
    }

    fn put(&mut self, key: Key, value: Value) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&index) = self.map.get(&key) {
            self.nodes[index].value = value;
            self.detach(index);
            self.push_front(index);
            return;
        }

        let node = Node { key: key.clone(), value, prev: None, next: None };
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

struct ShardedLruCache<Key, Value> {
    shards: Vec<Mutex<LruShard<Key, Value>>>,
}

impl<Key, Value> ShardedLruCache<Key, Value>
where
    Key: Hash + Eq + Clone,
    Value: Clone,
{
    fn new(total_capacity: usize, shard_count: usize) -> Self {
        assert!(shard_count > 0 && shard_count.is_power_of_two(), "Shard count must be a power of 2");
        let base = total_capacity / shard_count;
        let rem = total_capacity % shard_count;
        let shards = (0..shard_count)
            .map(|i| Mutex::new(LruShard::with_capacity(base + usize::from(i < rem))))
            .collect();
        Self { shards }
    }

    fn shard_of(&self, key: &Key) -> usize {
        let mut hasher = DefaultHasher::new();
        key.hash(&mut hasher);
        let h = hasher.finish();
        ((h ^ (h >> 16)) as usize) & (self.shards.len() - 1)
    }

    fn get(&self, key: &Key) -> Option<Value> {
        self.shards[self.shard_of(key)].lock().ok()?.get(key)
    }

    fn put(&self, key: Key, value: Value) {
        if let Ok(mut shard) = self.shards[self.shard_of(&key)].lock() {
            shard.put(key, value);
        }
    }
}

struct MyHashMap {
    buckets: Vec<Vec<(i32, i32)>>, // separate chaining
}

impl MyHashMap {
    fn new() -> Self {
        Self { buckets: vec![Vec::new(); 10007] } // prime bucket count
    }

    fn hash(&self, key: i32) -> usize {
        key as usize % self.buckets.len()
    }

    /// @param key non-negative key
    fn put(&mut self, key: i32, value: i32) {
        let h = self.hash(key);
        if let Some(pair) = self.buckets[h].iter_mut().find(|p| p.0 == key) {
            pair.1 = value;
        } else {
            self.buckets[h].push((key, value));
        }
    }

    /// @param key non-negative key
    fn get(&self, key: i32) -> i32 {
        self.buckets[self.hash(key)]
            .iter()
            .find_map(|&(k, v)| (k == key).then_some(v))
            .unwrap_or(-1)
    }

    /// @param key non-negative key
    fn remove(&mut self, key: i32) {
        let h = self.hash(key);
        self.buckets[h].retain(|&(k, _)| k != key);
    }
}

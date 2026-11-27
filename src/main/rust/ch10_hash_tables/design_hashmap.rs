struct MyHashMap {
    table: Vec<i32>,
}

impl MyHashMap {
    fn new() -> Self {
        Self { table: vec![-1; 1_000_001] }
    }

    /// @param key   hash key
    /// @param value value to store
    fn put(&mut self, key: i32, value: i32) {
        self.table[key as usize] = value;
    }

    /// @param key hash key
    /// @return    stored value or -1
    fn get(&self, key: i32) -> i32 {
        self.table[key as usize]
    }

    /// @param key hash key to remove
    fn remove(&mut self, key: i32) {
        self.table[key as usize] = -1;
    }
}

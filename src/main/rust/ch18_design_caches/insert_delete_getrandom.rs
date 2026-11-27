use rand::Rng;
use std::collections::HashMap;

struct RandomizedSet {
    list: Vec<i32>,
    index: HashMap<i32, usize>,
}

impl RandomizedSet {
    fn new() -> Self { RandomizedSet { list: Vec::new(), index: HashMap::new() } }

    /// @return true if newly inserted, false if already present
    fn insert(&mut self, val: i32) -> bool {
        if self.index.contains_key(&val) { return false; }     // already present
        self.index.insert(val, self.list.len());
        self.list.push(val);
        true
    }

    /// @return true if removed, false if absent
    fn remove(&mut self, val: i32) -> bool {
        let Some(pos) = self.index.remove(&val) else { return false; };  // absent
        let last = *self.list.last().unwrap();
        self.list[pos] = last;                // last element fills the hole
        self.index.insert(last, pos);         // ...and its index follows
        self.list.pop();                      // pop the back
        true
    }

    /// @return a uniformly random existing value
    fn get_random(&self) -> i32 {
        let i = rand::thread_rng().gen_range(0..self.list.len());
        self.list[i]
    }
}

use std::collections::HashMap;

struct FreqStack {
    freq: HashMap<i32, i32>,
    groups: HashMap<i32, Vec<i32>>,
    max_freq: i32,
}

impl FreqStack {
    fn new() -> Self {
        Self { freq: HashMap::new(), groups: HashMap::new(), max_freq: 0 }
    }

    /// @param val value to push
    fn push(&mut self, val: i32) {
        let count = self.freq.entry(val).or_insert(0);
        *count += 1;
        self.max_freq = self.max_freq.max(*count);
        self.groups.entry(*count).or_default().push(val);
    }

    /// @return the most frequent (most recent) element
    fn pop(&mut self) -> i32 {
        let value = self.groups.get_mut(&self.max_freq).unwrap().pop().unwrap();

        let f = self.freq.get_mut(&value).unwrap();
        *f -= 1;

        if self.groups.get(&self.max_freq).unwrap().is_empty() {
            self.max_freq -= 1;
        }

        value
    }
}

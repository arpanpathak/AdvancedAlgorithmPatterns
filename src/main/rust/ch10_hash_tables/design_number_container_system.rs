use std::collections::{BTreeSet, HashMap};

struct NumberContainers {
    index_to_number: HashMap<i32, i32>,
    number_to_indices: HashMap<i32, BTreeSet<i32>>,
}

impl NumberContainers {
    fn new() -> Self {
        Self {
            index_to_number: HashMap::new(),
            number_to_indices: HashMap::new(),
        }
    }

    /// @param index  position
    /// @param number new value
    fn change(&mut self, index: i32, number: i32) {
        if let Some(old) = self.index_to_number.insert(index, number) {
            if let Some(set) = self.number_to_indices.get_mut(&old) {
                set.remove(&index);
            }
        }
        self.number_to_indices.entry(number).or_default().insert(index);
    }

    /// @param number search value
    /// @return       smallest index holding it or -1
    fn find(&self, number: i32) -> i32 {
        self.number_to_indices
            .get(&number)
            .and_then(|s| s.first().map(|&v| v))
            .unwrap_or(-1)
    }
}

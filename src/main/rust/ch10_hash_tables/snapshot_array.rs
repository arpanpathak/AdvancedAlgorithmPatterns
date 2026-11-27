use std::collections::BTreeMap;

struct SnapshotArray {
    history: Vec<BTreeMap<i32, i32>>,
    snap_id: i32,
}

impl SnapshotArray {
    fn new(length: i32) -> Self {
        Self {
            history: vec![BTreeMap::from([(0, 0)]); length as usize],
            snap_id: 0,
        }
    }

    /// @param index index to set
    /// @param val   value
    fn set(&mut self, index: i32, val: i32) {
        self.history[index as usize].insert(self.snap_id, val);
    }

    /// @return the new snapshot id
    fn snap(&mut self) -> i32 {
        let id = self.snap_id;
        self.snap_id += 1;
        id
    }

    /// @param index   index to read
    /// @param snap_id snapshot id
    /// @return        value at that snapshot
    fn get(&self, index: i32, snap_id: i32) -> i32 {
        self.history[index as usize]
            .range(..=snap_id)
            .next_back()
            .map_or(0, |(_, &v)| v)
    }
}

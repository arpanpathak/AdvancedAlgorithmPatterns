use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param stones the positions of the stones, strictly increasing, starting at 0
    /// @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
    pub fn can_cross(stones: Vec<i32>) -> bool {
        let mut stone_map: HashMap<i32, HashSet<i32>> =
            stones.iter().map(|&s| (s, HashSet::new())).collect();
        if let Some(start) = stone_map.get_mut(&0) {
            start.insert(0);
        }

        for &stone in &stones {
            let jumps: Vec<i32> = stone_map[&stone].iter().map(|&x| x).collect();

            for k in jumps {
                for step in (k - 1).max(1)..=(k + 1) {
                    if let Some(next_jumps) = stone_map.get_mut(&(stone + step)) {
                        next_jumps.insert(step);
                    }
                }
            }
        }

        stones
            .last()
            .is_some_and(|last| !stone_map[last].is_empty())
    }
}

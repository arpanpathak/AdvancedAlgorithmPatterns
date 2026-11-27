use std::collections::HashMap;
use rand::Rng;

struct Solution {
    map: HashMap<i32, Vec<i32>>,
}

impl Solution {
    fn new(nums: Vec<i32>) -> Self {
        let mut map: HashMap<i32, Vec<i32>> = HashMap::new();

        for (i, num) in nums.into_iter().enumerate() {
            map.entry(num).or_default().push(i as i32);
        }
        Self { map }
    }

    /// @param target search value
    /// @return       a uniformly random matching index
    fn pick(&self, target: i32) -> i32 {
        let indices = &self.map[&target];
        indices[rand::thread_rng().gen_range(0..indices.len())]
    }
}

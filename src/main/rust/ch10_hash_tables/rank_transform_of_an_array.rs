use std::collections::HashMap;

impl Solution {
    /// @param arr input array
    /// @return    rank of each element (equal elements share a rank)
    pub fn array_rank_transform(arr: Vec<i32>) -> Vec<i32> {
        let mut sorted = arr.clone();
        sorted.sort_unstable();

        let mut rank: HashMap<i32, i32> = HashMap::new();
        let mut r = 1;

        for num in sorted {
            rank.entry(num).or_insert_with(|| { let v = r; r += 1; v });   // first occurrence only
        }

        arr.iter().map(|n| rank[n]).collect()
    }
}

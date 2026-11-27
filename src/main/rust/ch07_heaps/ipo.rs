use std::collections::BinaryHeap;

impl Solution {
    /// @param k       max number of projects
    /// @param w       starting capital
    /// @param profits profit[i] for project i
    /// @param capital capital[i] required by project i
    /// @return        maximum capital after at most k projects
    pub fn find_maximized_capital(k: i32, w: i32, profits: Vec<i32>, capital: Vec<i32>) -> i32 {
        let mut projects: Vec<(i32, i32)> = capital.into_iter().zip(profits).collect();
        projects.sort_unstable();

        let mut max_heap: BinaryHeap<i32> = BinaryHeap::new();
        let mut current = w;
        let mut i = 0;

        for _ in 0..k {
            while i < projects.len() && projects[i].0 <= current {
                max_heap.push(projects[i].1);
                i += 1;
            }
            let Some(profit) = max_heap.pop() else { break; };
            current += profit;
        }

        current
    }
}

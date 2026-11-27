use std::collections::BinaryHeap;

impl Solution {
    /// @param arr the array (sorted or not) to search in
    /// @param k   the number of closest elements to return
    /// @param x   the target value to be close to
    /// @return    the k closest elements, in sorted order
    pub fn find_closest_elements_heap(arr: Vec<i32>, k: i32, x: i32) -> Vec<i32> {
        let mut heap = BinaryHeap::new();

        for element in arr {
            heap.push(((element - x).abs(), element));
            if heap.len() > k as usize {
                heap.pop();
            }
        }
        let mut result: Vec<i32> = heap.into_iter().map(|(_, val)| val).collect();
        result.sort_unstable();
        result
    }
}

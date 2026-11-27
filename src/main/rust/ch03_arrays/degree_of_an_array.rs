use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @return     smallest subarray with the array's degree
    pub fn find_shortest_sub_array(nums: Vec<i32>) -> i32 {
        let mut first = HashMap::new();
        let mut count = HashMap::new();
        let (mut degree, mut length) = (0, 0);

        for (i, &num) in nums.iter().enumerate() {
            let start = *first.entry(num).or_insert(i);
            let freq = *count.entry(num).and_modify(|c| *c += 1).or_insert(1);
            let span = i - start + 1;

            if freq > degree {
                degree = freq;
                length = span;
            } else if freq == degree {
                length = length.min(span);
            }
        }
        length as i32
    }
}

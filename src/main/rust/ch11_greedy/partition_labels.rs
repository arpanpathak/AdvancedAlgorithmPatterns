impl Solution {
    /// @param s input string
    /// @return  partition lengths
    pub fn partition_labels(s: String) -> Vec<i32> {
        let mut last = [0usize; 26];

        for (i, b) in s.bytes().enumerate() {
            last[(b - b'a') as usize] = i;
        }

        let mut result = Vec::new();
        let (mut start, mut max_last) = (0, 0);

        for (i, b) in s.bytes().enumerate() {
            max_last = max_last.max(last[(b - b'a') as usize]);

            if i == max_last {
                result.push((i - start + 1) as i32);
                start = i + 1;
            }
        }

        result
    }
}

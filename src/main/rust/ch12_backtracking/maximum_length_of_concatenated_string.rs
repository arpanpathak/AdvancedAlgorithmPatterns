impl Solution {
    /// @param arr strings
    /// @return    longest unique-char concatenation
    pub fn max_length(arr: Vec<String>) -> i32 {
        fn backtrack(arr: &[String], index: usize, mask: u32, length: i32, best: &mut i32) {
            if index == arr.len() {
                *best = (*best).max(length);
                return;
            }

            backtrack(arr, index + 1, mask, length, best);

            let mut m = 0u32;

            for b in arr[index].bytes() {
                let bit = 1u32 << (b - b'a');
                if m & bit != 0 {
                    return;
                }
                m |= bit;
            }

            if mask & m == 0 {
                backtrack(arr, index + 1, mask | m, length + arr[index].len() as i32, best);
            }
        }

        let mut best = 0;
        backtrack(&arr, 0, 0, 0, &mut best);
        best
    }
}

impl Solution {
    /// @param boxes binary string
    /// @return      moves per box
    pub fn min_operations(boxes: String) -> Vec<i32> {
        let bytes: Vec<char> = boxes.chars().collect();
        let n = bytes.len();
        let mut result = vec![0; n];

        let (mut moves, mut count) = (0, 0);

        for i in 0..n {
            result[i] += moves;
            if bytes[i] == '1' { count += 1; }
            moves += count;
        }

        let (mut moves, mut count) = (0, 0);

        for i in (0..n).rev() {
            result[i] += moves;
            if bytes[i] == '1' { count += 1; }
            moves += count;
        }

        result
    }
}

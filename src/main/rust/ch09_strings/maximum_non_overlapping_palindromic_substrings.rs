impl Solution {
    pub fn max_palindromes(s: String, k: i32) -> i32 {
        let bytes = s.as_bytes();
        let n = bytes.len();
        let k = k as usize;
        let mut count = 0;
        let mut min_left: usize = 0;

        for i in 0..n {
            let odd_end = Self::expand_from_center(bytes, i, i, k, min_left);
            let even_end = Self::expand_from_center(bytes, i, i + 1, k, min_left);

            let end_pos = match (odd_end, even_end) {
                (Some(a), Some(b)) => Some(a.min(b)),
                (Some(a), None) => Some(a),
                (None, Some(b)) => Some(b),
                (None, None) => None,
            };

            if let Some(end) = end_pos {
                count += 1;
                min_left = end + 1;
            }
        }

        count
    }

    fn expand_from_center(
        bytes: &[u8],
        mut l: usize,
        mut r: usize,
        k: usize,
        min_left: usize,
    ) -> Option<usize> {
        let n = bytes.len();

        while l >= min_left && r < n && bytes[l] == bytes[r] {
            if r - l + 1 >= k {
                return Some(r);
            }
            if l == 0 {
                break;
            }
            l -= 1;
            r += 1;
        }

        None
    }
}

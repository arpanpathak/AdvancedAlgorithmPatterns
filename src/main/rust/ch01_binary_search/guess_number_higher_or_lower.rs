use std::cmp::Ordering;

impl Solution {
    /* Stub of the LeetCode API: secret = 6. */
    fn guess(num: i32) -> i32 {
        match 6.cmp(&num) {
            Ordering::Less => -1,
            Ordering::Equal => 0,
            Ordering::Greater => 1,
        }
    }

    /// @param n the upper bound of the secret range [1, n]
    /// @return  the secret number
    pub fn guess_number(n: i32) -> i32 {
        let (mut start, mut end) = (1i64, n as i64);

        while start <= end {
            let mid = start + (end - start) / 2;
            match Self::guess(mid as i32).cmp(&0) {
                Ordering::Equal => return mid as i32,
                Ordering::Less => end = mid - 1,
                Ordering::Greater => start = mid + 1,
            }
        }
        -1
    }
}

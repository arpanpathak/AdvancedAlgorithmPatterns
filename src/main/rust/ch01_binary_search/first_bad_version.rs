impl Solution {
    /* Stub of the LeetCode API. In the real problem this is provided. */
    fn is_bad_version(version: i32) -> bool { version >= 3 }

    /// @param n the total number of versions, numbered 1..n
    /// @return  the first version that is bad (isBadVersion returns true)
    pub fn first_bad_version(n: i32) -> i32 {
        let (mut start, mut end) = (1i64, n as i64);

        while start < end {
            let mid = start + (end - start) / 2;
            if Self::is_bad_version(mid as i32) {
                end = mid;
            } else {
                start = mid + 1;
            }
        }
        start as i32
    }
}

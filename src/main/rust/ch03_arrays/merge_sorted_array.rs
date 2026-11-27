impl Solution {
    /// @param nums1 destination (length m+n, first m valid)
    /// @param m     valid length of nums1
    /// @param nums2 source (sorted)
    /// @param n     length of nums2
    pub fn merge(nums1: &mut Vec<i32>, m: i32, nums2: &mut Vec<i32>, n: i32) {
        let (mut x, mut y, mut ptr) = (m as usize, n as usize, (m + n) as usize);

        while x > 0 && y > 0 {
            if nums1[x - 1] > nums2[y - 1] {       // fill from the back
                nums1[ptr - 1] = nums1[x - 1];
                x -= 1;
            } else {
                nums1[ptr - 1] = nums2[y - 1];
                y -= 1;
            }
            ptr -= 1;
        }

        while y > 0 {                              // nums2 leftovers
            nums1[ptr - 1] = nums2[y - 1];
            y -= 1;
            ptr -= 1;
        }
    }
}

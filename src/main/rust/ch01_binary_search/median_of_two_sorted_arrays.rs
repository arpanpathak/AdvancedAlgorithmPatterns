impl Solution {
    /// @param nums1 the first sorted array (may be empty)
    /// @param nums2 the second sorted array (may be empty)
    /// @return      the median of the combined sorted sequence
    pub fn find_median_sorted_arrays(nums1: Vec<i32>, nums2: Vec<i32>) -> f64 {
        if nums1.len() > nums2.len() {
            return Self::find_median_sorted_arrays(nums2, nums1);
        }
        let (m, n) = (nums1.len(), nums2.len());
        let (mut start, mut end) = (0usize, m);

        while start <= end {
            let px = start + (end - start) / 2;
            let py = (m + n + 1) / 2 - px;

            let left_x = nums1.get(px.wrapping_sub(1)).map_or(i32::MIN, |&v| v);
            let right_x = nums1.get(px).map_or(i32::MAX, |&v| v);
            let left_y = nums2.get(py.wrapping_sub(1)).map_or(i32::MIN, |&v| v);
            let right_y = nums2.get(py).map_or(i32::MAX, |&v| v);

            if left_x <= right_y && left_y <= right_x {
                let left_max = left_x.max(left_y) as f64;
                return if (m + n) % 2 == 0 {
                    (left_max + right_x.min(right_y) as f64) / 2.0
                } else {
                    left_max
                };
            }
            if left_x > right_y {
                end = px - 1; // guaranteed px > 0 since left_x > i32::MIN
            } else {
                start = px + 1;
            }
        }
        unreachable!("valid sorted inputs always have a median partition")
    }
}

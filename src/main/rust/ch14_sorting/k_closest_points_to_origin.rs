use rand::Rng;
use std::cmp::Ordering;

impl Solution {
    /// @param points points[i] = [x, y]
    /// @param k      how many closest to return
    /// @return       the k closest points to the origin (any order)
    pub fn k_closest(mut points: Vec<Vec<i32>>, k: i32) -> Vec<Vec<i32>> {
        let dist = |p: &[i32]| p[0] * p[0] + p[1] * p[1];

        let partition = |pts: &mut [Vec<i32>], start: usize, end: usize| -> usize {
            let pivot_idx = rand::thread_rng().gen_range(start..=end);
            pts.swap(pivot_idx, end);
            let pivot_dist = dist(&pts[end]);

            let mut i = start;

            for j in start..end {
                if dist(&pts[j]) <= pivot_dist {
                    pts.swap(i, j);
                    i += 1;
                }
            }
            pts.swap(i, end);
            i
        };

        let k = k as usize;
        let (mut start, mut end) = (0, points.len() - 1);

        while start < end {
            let pivot_index = partition(&mut points, start, end);
            match pivot_index.cmp(&(k - 1)) {
                Ordering::Less => start = pivot_index + 1,
                Ordering::Greater => end = pivot_index - 1,
                Ordering::Equal => break,
            }
        }
        points.truncate(k);
        points
    }
}

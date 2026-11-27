use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param n        number of rooms (0..n-1)
    /// @param meetings meetings[i] = [start, end]
    /// @return         the room that hosted the most meetings (smallest index on ties)
    pub fn most_booked(n: i32, mut meetings: Vec<Vec<i32>>) -> i32 {
        meetings.sort_unstable();

        let n = n as usize;
        let mut usage = vec![0i32; n];
        let mut busy: BinaryHeap<Reverse<(i64, usize)>> = BinaryHeap::new();
        let mut free: BinaryHeap<Reverse<usize>> = (0..n).map(Reverse).collect();

        for m in meetings {
            let (start, duration) = (m[0] as i64, (m[1] - m[0]) as i64);

            while busy.peek().is_some_and(|&Reverse((end_time, _))| end_time <= start) {
                if let Some(Reverse((_, idx))) = busy.pop() {
                    free.push(Reverse(idx));
                }
            }

            if let Some(Reverse(room)) = free.pop() {
                busy.push(Reverse((start + duration, room)));
                usage[room] += 1;
            } else if let Some(Reverse((end_time, room))) = busy.pop() {
                busy.push(Reverse((end_time + duration, room)));
                usage[room] += 1;
            }
        }

        usage
            .iter()
            .enumerate()
            .max_by_key(|&(i, &count)| (count, Reverse(i)))
            .map_or(0, |(i, _)| i as i32)
    }
}

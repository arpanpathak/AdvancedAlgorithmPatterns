use std::collections::BinaryHeap;

impl Solution {
    /// @param a count of 'a'
    /// @param b count of 'b'
    /// @param c count of 'c'
    /// @return  the longest happy string
    pub fn longest_diverse_string(a: i32, b: i32, c: i32) -> String {
        let mut heap: BinaryHeap<(i32, char)> = [(a, 'a'), (b, 'b'), (c, 'c')]
            .into_iter()
            .filter(|&(cnt, _)| cnt > 0)
            .collect();

        let mut result = String::new();
        let (mut last, mut run) = (' ', 0);

        while let Some((cnt, ch)) = heap.pop() {
            if last == ch && run == 2 {
                let Some((alt_cnt, alt)) = heap.pop() else { break; };
                result.push(alt);
                (last, run) = (alt, 1);
                if alt_cnt > 1 { heap.push((alt_cnt - 1, alt)); }
                heap.push((cnt, ch));
            } else {
                result.push(ch);
                if cnt > 1 { heap.push((cnt - 1, ch)); }
                if last == ch { run += 1; } else { (last, run) = (ch, 1); }
            }
        }

        result
    }
}

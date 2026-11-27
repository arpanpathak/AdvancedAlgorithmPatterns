// LeetCode Rust Signature
impl Solution {
    pub fn prefix_count(words: Vec<String>, prefix: String) -> i32 {
        let mut nodes = vec![([None::<usize>; 26], 0i32)];

        for word in &words {
            let mut curr = 0;

            for b in word.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], 0));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
                nodes[curr].1 += 1;
            }
        }

        let mut curr = 0;

        for b in prefix.bytes() {
            let Some(next) = nodes[curr].0[(b - b'a') as usize] else {
                return 0;
            };
            curr = next;
        }
        nodes[curr].1
    }
}

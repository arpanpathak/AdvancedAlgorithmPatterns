// LeetCode Rust Signature
impl Solution {
    pub fn word_squares(words: Vec<String>) -> Vec<Vec<String>> {
        let n = words[0].len();
        let mut nodes = vec![([None::<usize>; 26], Vec::<usize>::new())];

        for (idx, word) in words.iter().enumerate() {
            let mut curr = 0;

            for b in word.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], Vec::new()));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
                nodes[curr].1.push(idx);
            }
        }

        fn backtrack(
            square: &mut Vec<usize>,
            words: &[String],
            n: usize,
            nodes: &[([Option<usize>; 26], Vec<usize>)],
            result: &mut Vec<Vec<String>>,
        ) {
            if square.len() == n {
                result.push(square.iter().map(|&i| words[i].clone()).collect());
                return;
            }
            let col = square.len();
            let mut curr = 0;

            for &row_idx in square.iter() {
                let Some(next) = nodes[curr].0[(words[row_idx].as_bytes()[col] - b'a') as usize] else {
                    return;
                };
                curr = next;
            }

            for &idx in &nodes[curr].1 {
                square.push(idx);
                backtrack(square, words, n, nodes, result);
                square.pop();
            }
        }

        let mut result = Vec::new();
        let mut square = Vec::with_capacity(n);

        for i in 0..words.len() {
            square.push(i);
            backtrack(&mut square, &words, n, &nodes, &mut result);
            square.pop();
        }

        result
    }
}

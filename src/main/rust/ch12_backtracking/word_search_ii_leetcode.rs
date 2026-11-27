// LeetCode Rust Signature
use std::collections::HashMap;

struct TrieNode {
    children: HashMap<char, TrieNode>,
    word: Option<String>,
}

impl TrieNode {
    fn new() -> Self {
        Self { children: HashMap::new(), word: None }
    }
}

impl Solution {
    /// @param board letter grid
    /// @param words dictionary
    /// @return      all words found on the board
    pub fn find_words(mut board: Vec<Vec<char>>, words: Vec<String>) -> Vec<String> {
        let mut root = TrieNode::new();

        for w in &words {
            let mut node = &mut root;

            for ch in w.chars() {
                node = node.children.entry(ch).or_insert_with(TrieNode::new);
            }
            node.word = Some(w.clone());
        }

        let (m, n) = (board.len(), board[0].len());
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
        let mut result = Vec::new();

        fn dfs(
            board: &mut Vec<Vec<char>>,
            r: i32,
            c: i32,
            node: &mut TrieNode,
            m: i32,
            n: i32,
            dirs: &[(i32, i32)],
            result: &mut Vec<String>,
        ) {
            if r < 0 || c < 0 || r >= m || c >= n {
                return;
            }
            let ch = board[r as usize][c as usize];
            if ch == '#' {
                return;
            }

            let Some(next) = node.children.get_mut(&ch) else {
                return;
            };

            if let Some(word) = next.word.take() {
                result.push(word);
            }

            board[r as usize][c as usize] = '#';

            for (dr, dc) in dirs {
                dfs(board, r + dr, c + dc, next, m, n, dirs, result);
            }
            board[r as usize][c as usize] = ch;
        }

        for r in 0..m {
            for c in 0..n {
                dfs(&mut board, r as i32, c as i32, &mut root, m as i32, n as i32, &dirs, &mut result);
            }
        }

        result
    }
}

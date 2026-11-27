// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: [Option<NodeIndex>; 26],
    word: Option<String>,
}

struct TrieArena {
    nodes: Vec<TrieNode>,
}

impl TrieArena {
    fn new() -> Self {
        Self { nodes: vec![TrieNode::default()] }
    }

    fn insert(&mut self, word: &str) {
        let mut curr: NodeIndex = 0;

        for b in word.bytes() {
            let idx = (b - b'a') as usize;
            let next = match self.nodes[curr].children[idx] {
                Some(child) => child,
                None => {
                    let new_idx = self.nodes.len();
                    self.nodes.push(TrieNode::default());
                    self.nodes[curr].children[idx] = Some(new_idx);
                    new_idx
                }
            };
            curr = next;
        }
        self.nodes[curr].word = Some(word.to_string());
    }
}

pub fn find_words_arena(mut board: Vec<Vec<char>>, words: Vec<String>) -> Vec<String> {
    let mut arena = TrieArena::new();

    for w in &words {
        arena.insert(w);
    }

    let (m, n) = (board.len(), board[0].len());
    let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
    let mut result = Vec::new();

    fn dfs(
        board: &mut Vec<Vec<char>>,
        r: isize,
        c: isize,
        node_idx: NodeIndex,
        arena: &mut TrieArena,
        dirs: &[(isize, isize)],
        result: &mut Vec<String>,
    ) {
        let (m, n) = (board.len() as isize, board[0].len() as isize);
        if r < 0 || c < 0 || r >= m || c >= n {
            return;
        }
        let ch = board[r as usize][c as usize];
        if ch == '#' {
            return;
        }

        let Some(next_idx) = arena.nodes[node_idx].children[(ch as u8 - b'a') as usize] else {
            return;
        };

        if let Some(word) = arena.nodes[next_idx].word.take() {
            result.push(word);
        }

        board[r as usize][c as usize] = '#';

        for &(dr, dc) in dirs {
            dfs(board, r + dr, c + dc, next_idx, arena, dirs, result);
        }
        board[r as usize][c as usize] = ch;
    }

    for r in 0..m {
        for c in 0..n {
            dfs(&mut board, r as isize, c as isize, 0, &mut arena, &dirs, &mut result);
        }
    }

    result
}

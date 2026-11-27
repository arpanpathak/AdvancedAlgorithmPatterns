use std::collections::HashSet;

impl Solution {
    /// @param board 9x9 Sudoku board with '.' for empty cells
    /// @return      true iff no row, column, or 3x3 box contains duplicates
    pub fn is_valid_sudoku(board: Vec<Vec<char>>) -> bool {
        let mut rows = vec![HashSet::new(); 9];
        let mut cols = vec![HashSet::new(); 9];
        let mut boxes = vec![HashSet::new(); 9];

        for i in 0..9 {
            for j in 0..9 {
                let c = board[i][j];
                if c == '.' {
                    continue;
                }

                let box_idx = (i / 3) * 3 + j / 3;  // 0..8 box index
                if !rows[i].insert(c) || !cols[j].insert(c) || !boxes[box_idx].insert(c) {
                    return false;
                }
            }
        }

        true
    }
}

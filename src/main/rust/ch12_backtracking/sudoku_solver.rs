impl Solution {
    /// @param board 9x9 Sudoku board, '.' for empty cells; solved in place
    pub fn solve_sudoku(board: &mut Vec<Vec<char>>) {
        fn is_valid(board: &Vec<Vec<char>>, row: usize, col: usize, ch: char) -> bool {
            for i in 0..9 {
                if board[row][i] == ch || board[i][col] == ch { return false; }  // row & column
                let (br, bc) = (3 * (row / 3) + i / 3, 3 * (col / 3) + i % 3);
                if board[br][bc] == ch { return false; }          // the 3x3 box
            }

            true
        }

        fn solve(board: &mut Vec<Vec<char>>) -> bool {
            for row in 0..9 {
                for col in 0..9 {
                    if board[row][col] == '.' {                   // an empty cell
                        for ch in '1'..='9' {
                            if is_valid(board, row, col, ch) {
                                board[row][col] = ch;             // choose
                                if solve(board) { return true; }  // this digit led to a solution
                                board[row][col] = '.';            // undo (the backtrack)
                            }
                        }

                        return false;                             // no digit works here: dead end
                    }
                }
            }
            true                                                  // no empty cells: solved
        }

        solve(board);
    }
}

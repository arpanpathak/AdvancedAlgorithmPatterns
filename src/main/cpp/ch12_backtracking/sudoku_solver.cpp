#include <vector>

class SudokuSolver {
    bool isValid(std::vector<std::vector<char>>& board, int row, int col, char ch) {
        for (int i = 0; i < 9; i++) {
            if (board[row][i] == ch || board[i][col] == ch) return false;   // row & column
            int boxRow = 3 * (row / 3) + i / 3;              // walk the 3x3 box
            int boxCol = 3 * (col / 3) + i % 3;
            if (board[boxRow][boxCol] == ch) return false;
        }

        return true;
    }

    bool solve(std::vector<std::vector<char>>& board) {
        for (int row = 0; row < 9; row++) {
            for (int col = 0; col < 9; col++) {
                if (board[row][col] == '.') {                // an empty cell
                    for (char ch = '1'; ch <= '9'; ch++) {
                        if (isValid(board, row, col, ch)) {
                            board[row][col] = ch;            // choose
                            if (solve(board)) return true;   // this digit led to a solution
                            board[row][col] = '.';           // undo (the backtrack)
                        }
                    }

                    return false;                            // no digit works here: dead end
                }
            }
        }

        return true;                                         // no empty cells: solved
    }

public:
    /**
     * @param board 9x9 Sudoku board, '.' for empty cells; solved in place
     */
    void solveSudoku(std::vector<std::vector<char>>& board) {
        solve(board);
    }
};

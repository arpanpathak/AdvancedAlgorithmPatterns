#include <set>
#include <vector>

class ValidSudoku {
public:
    /**
     * @param board 9x9 Sudoku board with '.' for empty cells
     * @return      true iff no row, column, or 3x3 box contains duplicates
     */
    bool isValidSudoku(std::vector<std::vector<char>>& board) {
        std::set<char> rows[9], cols[9], boxes[9];

        for (int i = 0; i < 9; i++) {
            for (int j = 0; j < 9; j++) {
                char c = board[i][j];
                if (c == '.') continue;

                int box = (i / 3) * 3 + j / 3;        // 0..8 box index
                if (rows[i].count(c) || cols[j].count(c) || boxes[box].count(c)) {
                    return false;
                }
                rows[i].insert(c);
                cols[j].insert(c);
                boxes[box].insert(c);
            }
        }

        return true;
    }
};

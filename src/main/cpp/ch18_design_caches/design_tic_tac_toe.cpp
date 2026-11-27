#include <vector>

class TicTacToe {
    std::vector<int> rows, cols;
    int diagonal = 0, antiDiagonal = 0;
    int n;

public:
    TicTacToe(int n) : n(n), rows(n, 0), cols(n, 0) {}

    /**
     * @param row    move row
     * @param col    move col
     * @param player 1 or 2
     * @return       winner (1/2) or 0
     */
    int move(int row, int col, int player) {
        int mark = player == 1 ? 1 : -1;

        rows[row] += mark;
        cols[col] += mark;
        if (row == col) diagonal += mark;
        if (row + col == n - 1) antiDiagonal += mark;

        if (rows[row] == n || cols[col] == n || diagonal == n || antiDiagonal == n ||
            rows[row] == -n || cols[col] == -n || diagonal == -n || antiDiagonal == -n) {
            return player;
        }

        return 0;
    }
};

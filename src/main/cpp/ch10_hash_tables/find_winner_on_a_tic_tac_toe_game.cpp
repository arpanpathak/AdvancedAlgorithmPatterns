#include <vector>
#include <string>

class FindWinnerOnATicTacToeGame {
    char board[3][3] = {};

    bool win(int r, int c, char p) {
        bool row = true, col = true, diag = true, anti = true;

        for (int i = 0; i < 3; i++) {
            row &= board[r][i] == p;
            col &= board[i][c] == p;
            diag &= board[i][i] == p;
            anti &= board[i][2 - i] == p;
        }

        return row || col || diag || anti;
    }

public:
    /**
     * @param moves alternating A/B placements
     * @return      "A", "B", "Draw", or "Pending"
     */
    std::string tictactoe(std::vector<std::vector<int>>& moves) {
        for (int i = 0; i < (int)moves.size(); i++) {
            char p = i % 2 == 0 ? 'A' : 'B';
            board[moves[i][0]][moves[i][1]] = p;

            if (win(moves[i][0], moves[i][1], p)) return std::string(1, p);
        }

        return moves.size() == 9 ? "Draw" : "Pending";
    }
};

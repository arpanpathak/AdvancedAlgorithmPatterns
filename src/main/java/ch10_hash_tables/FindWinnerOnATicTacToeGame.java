public class FindWinnerOnATicTacToeGame {
    private char[][] board = new char[3][3];

    private boolean win(int r, int c, char p) {
        boolean row = true, col = true, diag = true, anti = true;

        for (int i = 0; i < 3; i++) {
            row &= board[r][i] == p;
            col &= board[i][c] == p;
            diag &= board[i][i] == p;
            anti &= board[i][2 - i] == p;
        }

        return row || col || diag || anti;
    }

    /**
     * @param moves alternating A/B placements
     * @return      "A", "B", "Draw", or "Pending"
     */
    public String tictactoe(int[][] moves) {
        for (int i = 0; i < moves.length; i++) {
            char p = i % 2 == 0 ? 'A' : 'B';
            board[moves[i][0]][moves[i][1]] = p;

            if (win(moves[i][0], moves[i][1], p)) return String.valueOf(p);
        }

        return moves.length == 9 ? "Draw" : "Pending";
    }
}

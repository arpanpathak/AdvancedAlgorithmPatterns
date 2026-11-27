public class NQueensII {
    private int count = 0;

    private boolean safe(int[] placed, int row, int col) {
        for (int r = 0; r < row; r++) {
            if (placed[r] == col || Math.abs(placed[r] - col) == row - r) return false;
        }

        return true;
    }

    private void backtrack(int[] placed, int n, int row) {
        if (row == n) { count++; return; }

        for (int col = 0; col < n; col++) {
            if (safe(placed, row, col)) {
                placed[row] = col;
                backtrack(placed, n, row + 1);
            }
        }
    }

    /**
     * @param n board size
     * @return  number of solutions
     */
    public int totalNQueens(int n) {
        count = 0;
        backtrack(new int[n], n, 0);
        return count;
    }
}

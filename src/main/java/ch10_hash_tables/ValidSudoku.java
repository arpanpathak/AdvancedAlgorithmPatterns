import java.util.*;

public class ValidSudoku {
    /**
     * @param board 9x9 Sudoku board with '.' for empty cells
     * @return      true iff no row, column, or 3x3 box contains duplicates
     */
    public boolean isValidSudoku(char[][] board) {
        Set<Character>[] rows = new HashSet[9];
        Set<Character>[] cols = new HashSet[9];
        Set<Character>[] boxes = new HashSet[9];

        for (int i = 0; i < 9; i++) {
            rows[i] = new HashSet<>();
            cols[i] = new HashSet<>();
            boxes[i] = new HashSet<>();
        }

        for (int i = 0; i < 9; i++) {
            for (int j = 0; j < 9; j++) {
                char c = board[i][j];
                if (c == '.') continue;

                int box = (i / 3) * 3 + j / 3;        // 0..8 box index
                if (!rows[i].add(c) || !cols[j].add(c) || !boxes[box].add(c)) {
                    return false;
                }
            }
        }

        return true;
    }
}

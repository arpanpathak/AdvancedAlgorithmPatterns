public class SetMatrixZeroes {
    /**
     * @param matrix m x n matrix (zeroed in place, O(1) space)
     */
    public void setZeroes(int[][] matrix) {
        boolean firstRow = false, firstCol = false;

        for (int j = 0; j < matrix[0].length; j++) if (matrix[0][j] == 0) firstRow = true;
        for (int[] row : matrix) if (row[0] == 0) firstCol = true;

        for (int i = 1; i < matrix.length; i++) {        // mark with the lanes
            for (int j = 1; j < matrix[0].length; j++) {
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for (int i = 1; i < matrix.length; i++) {        // zero out by markers
            for (int j = 1; j < matrix[0].length; j++) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
            }
        }

        if (firstRow) Arrays.fill(matrix[0], 0);         // restore
        if (firstCol) for (int[] row : matrix) row[0] = 0;
    }
}

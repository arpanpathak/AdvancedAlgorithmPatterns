import java.util.*;

public class SlidingPuzzle {
    private static final int[][] DIRS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /**
     * @param board 2x3 puzzle board
     * @return      min moves to "123450", or -1
     */
    public int slidingPuzzle(int[][] board) {
        String target = "123450";
        StringBuilder sb = new StringBuilder();

        for (int[] row : board) for (int v : row) sb.append(v);
        String start = sb.toString();

        if (start.equals(target)) return 0;

        Set<String> visited = new HashSet<>();
        Queue<String> queue = new LinkedList<>();
        queue.offer(start);
        visited.add(start);
        int moves = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();

            for (int i = 0; i < size; i++) {
                String cur = queue.poll();
                if (cur.equals(target)) return moves;

                int z = cur.indexOf('0');
                int r = z / 3, c = z % 3;

                for (int[] d : DIRS) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr >= 0 && nr < 2 && nc >= 0 && nc < 3) {
                        char[] chars = cur.toCharArray();
                        chars[z] = chars[nr * 3 + nc];
                        chars[nr * 3 + nc] = '0';

                        String next = new String(chars);
                        if (visited.add(next)) queue.offer(next);
                    }
                }
            }
            moves++;
        }

        return -1;
    }
}

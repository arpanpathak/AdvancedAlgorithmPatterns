import java.util.*;

public class NColoringGreedy {
    /**
     * @param n     vertex count
     * @param paths undirected edges (1-based)
     * @return      a valid 4-coloring
     */
    public int[] gardenNoAdj(int n, int[][] paths) {
        List<Integer>[] graph = new ArrayList[n];

        for (int i = 0; i < n; i++) graph[i] = new ArrayList<>();

        for (int[] p : paths) {
            graph[p[0] - 1].add(p[1] - 1);
            graph[p[1] - 1].add(p[0] - 1);
        }

        int[] colors = new int[n];

        for (int i = 0; i < n; i++) {
            boolean[] used = new boolean[5];

            for (int nb : graph[i]) if (colors[nb] != 0) used[colors[nb]] = true;

            for (int c = 1; c <= 4; c++) {
                if (!used[c]) { colors[i] = c; break; }
            }
        }

        return colors;
    }
}

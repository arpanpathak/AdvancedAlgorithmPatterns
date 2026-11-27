import java.util.*;

public class IsGraphBipartite {
    private static final int NONE = 0, A = 1, B = 2;

    /**
     * @param graph adjacency list of an undirected graph
     * @return      true iff the graph can be split into two independent sets
     */
    public boolean isBipartite(int[][] graph) {
        int[] color = new int[graph.length];            // 0 = unseen, 1/2 = sides

        for (int i = 0; i < graph.length; i++) {
            if (color[i] != NONE) continue;             // component already colored
            color[i] = A;

            Queue<Integer> q = new LinkedList<>();
            q.offer(i);

            while (!q.isEmpty()) {
                int cur = q.poll();

                for (int n : graph[cur]) {
                    if (color[n] == color[cur]) return false;   // CONFLICT
                    if (color[n] == NONE) {
                        color[n] = color[cur] == A ? B : A;     // paint the other side
                        q.offer(n);
                    }
                }
            }
        }

        return true;
    }
}

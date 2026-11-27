import java.util.*;

public class ShortestPathVisitingAllNodes {
    /**
     * @param graph adjacency list
     * @return      shortest path length visiting every node
     */
    public int shortestPathLength(int[][] graph) {
        int n = graph.length;
        int target = (1 << n) - 1;
        boolean[][] visited = new boolean[n][target + 1];
        Deque<int[]> queue = new ArrayDeque<>();     // {node, mask, steps}

        for (int i = 0; i < n; i++) {                // every node can start the walk
            queue.add(new int[]{i, 1 << i, 0});
            visited[i][1 << i] = true;
        }

        while (!queue.isEmpty()) {
            int[] state = queue.poll();
            int node = state[0], mask = state[1], steps = state[2];
            if (mask == target) return steps;        // visited everything: done

            for (int next : graph[node]) {
                int newMask = mask | (1 << next);
                if (!visited[next][newMask]) {
                    visited[next][newMask] = true;
                    queue.add(new int[]{next, newMask, steps + 1});
                }
            }
        }

        return -1;
    }
}

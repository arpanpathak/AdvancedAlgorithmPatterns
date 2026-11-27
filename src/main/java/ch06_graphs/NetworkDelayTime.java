import java.util.*;

public class NetworkDelayTime {
    /**
     * @param times directed [u, v, weight] edges
     * @param n     node count (1-indexed)
     * @param k     source node
     * @return      time for all nodes to receive the signal, or -1
     */
    public int networkDelayTime(int[][] times, int n, int k) {
        List<int[]>[] adj = new List[n + 1];

        for (int i = 1; i <= n; i++) adj[i] = new ArrayList<>();
        for (int[] t : times) adj[t[0]].add(new int[]{t[1], t[2]});

        int[] dist = new int[n + 1];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[k] = 0;

        PriorityQueue<int[]> pq = new PriorityQueue<>(Comparator.comparingInt(a -> a[0]));
        pq.offer(new int[]{0, k});

        int visited = 0, maxDelay = 0;

        while (!pq.isEmpty()) {
            int[] top = pq.poll();
            int time = top[0], u = top[1];

            if (time > dist[u]) continue;        // stale entry

            visited++;
            maxDelay = Math.max(maxDelay, time);

            for (int[] e : adj[u]) {
                int v = e[0], w = e[1];
                if (dist[u] + w < dist[v]) {     // relaxation
                    dist[v] = dist[u] + w;
                    pq.offer(new int[]{dist[v], v});
                }
            }
        }

        return visited == n ? maxDelay : -1;
    }
}

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

public class PowerGridMaintenance {
    private int[] parent;
    private int[] rank;

    public int[] processQueries(int c, int[][] connections, int[][] queries) {
        parent = new int[c + 1];
        rank = new int[c + 1];

        for (int i = 1; i <= c; i++) {
            parent[i] = i;
        }

        for (int[] edge : connections) {
            union(edge[0], edge[1]);
        }

        Map<Integer, PriorityQueue<Integer>> heaps = new HashMap<>();

        for (int station = 1; station <= c; station++) {
            heaps.computeIfAbsent(find(station), k -> new PriorityQueue<>()).offer(station);
        }

        boolean[] online = new boolean[c + 1];
        Arrays.fill(online, true);
        List<Integer> answers = new ArrayList<>();

        for (int[] query : queries) {
            int type = query[0];
            int x = query[1];

            if (type == 2) {
                online[x] = false;
                continue;
            }

            if (online[x]) {
                answers.add(x);
                continue;
            }

            PriorityQueue<Integer> heap = heaps.get(find(x));

            while (heap != null && !heap.isEmpty() && !online[heap.peek()]) {
                heap.poll();
            }
            answers.add((heap == null || heap.isEmpty()) ? -1 : heap.peek());
        }

        int[] result = new int[answers.size()];

        for (int i = 0; i < answers.size(); i++) {
            result[i] = answers.get(i);
        }

        return result;
    }

    private int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }

        return x;
    }

    private void union(int a, int b) {
        int ra = find(a);
        int rb = find(b);
        if (ra == rb) {
            return;
        }
        if (rank[ra] < rank[rb]) {
            parent[ra] = rb;
        } else if (rank[ra] > rank[rb]) {
            parent[rb] = ra;
        } else {
            parent[rb] = ra;
            rank[ra]++;
        }
    }
}

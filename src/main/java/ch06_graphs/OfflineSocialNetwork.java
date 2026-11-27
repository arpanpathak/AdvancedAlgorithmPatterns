import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class OfflineSocialNetwork {
    public record Op(String type, String a, String b) {}

    private List<int[]>[] tree;
    private int[][] queries;
    private int[] parent;
    private int[] size;
    private Deque<int[]> history;
    private List<Boolean> answers;

    @SuppressWarnings("unchecked")
    public List<Boolean> process(List<Op> ops) {
        int q = ops.size();
        answers = new ArrayList<>();
        if (q == 0) {
            return answers;
        }

        Map<String, Integer> idMap = new HashMap<>();
        Map<Long, Integer> activeSince = new HashMap<>();
        tree = new ArrayList[4 * q];

        for (int i = 0; i < 4 * q; i++) {
            tree[i] = new ArrayList<>();
        }
        queries = new int[q][];

        for (int t = 0; t < q; t++) {
            Op op = ops.get(t);
            int u = idMap.computeIfAbsent(op.a(), k -> idMap.size());
            int v = idMap.computeIfAbsent(op.b(), k -> idMap.size());
            int lo = Math.min(u, v);
            int hi = Math.max(u, v);
            long key = (((long) lo) << 32) | (hi & 0xffffffffL);

            if ("friend".equals(op.type())) {
                activeSince.putIfAbsent(key, t);
            } else if ("unfriend".equals(op.type())) {
                Integer start = activeSince.remove(key);
                if (start != null && start <= t - 1) {
                    addInterval(1, 0, q - 1, start, t - 1, new int[]{lo, hi});
                }
            } else {
                queries[t] = new int[]{u, v};
            }
        }

        for (Map.Entry<Long, Integer> entry : activeSince.entrySet()) {
            long key = entry.getKey();
            int lo = (int) (key >>> 32);
            int hi = (int) key;
            addInterval(1, 0, q - 1, entry.getValue(), q - 1, new int[]{lo, hi});
        }

        int n = idMap.size();
        parent = new int[n];
        size = new int[n];

        for (int i = 0; i < n; i++) {
            parent[i] = i;
            size[i] = 1;
        }
        history = new ArrayDeque<>();

        dfs(1, 0, q - 1);
        return answers;
    }

    private void addInterval(int node, int l, int r, int ql, int qr, int[] edge) {
        if (ql > r || qr < l) {
            return;
        }
        if (ql <= l && r <= qr) {
            tree[node].add(edge);
            return;
        }
        int mid = (l + r) >>> 1;
        addInterval(node * 2, l, mid, ql, qr, edge);
        addInterval(node * 2 + 1, mid + 1, r, ql, qr, edge);
    }

    private int find(int x) {
        while (parent[x] != x) {
            x = parent[x];
        }

        return x;
    }

    private void union(int u, int v) {
        int ru = find(u);
        int rv = find(v);
        if (ru == rv) {
            return;
        }
        if (size[ru] < size[rv]) {
            int tmp = ru;
            ru = rv;
            rv = tmp;
        }
        parent[rv] = ru;
        size[ru] += size[rv];
        history.push(new int[]{rv, ru});
    }

    private void rollback(int checkpoint) {
        while (history.size() > checkpoint) {
            int[] entry = history.pop();
            parent[entry[0]] = entry[0];
            size[entry[1]] -= size[entry[0]];
        }
    }

    private void dfs(int node, int l, int r) {
        int checkpoint = history.size();

        for (int[] edge : tree[node]) {
            union(edge[0], edge[1]);
        }

        if (l == r) {
            if (queries[l] != null) {
                answers.add(find(queries[l][0]) == find(queries[l][1]));
            }
        } else {
            int mid = (l + r) >>> 1;
            dfs(node * 2, l, mid);
            dfs(node * 2 + 1, mid + 1, r);
        }

        rollback(checkpoint);
    }
}

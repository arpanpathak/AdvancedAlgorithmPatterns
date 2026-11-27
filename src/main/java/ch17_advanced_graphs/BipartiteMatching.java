import java.util.*;

public class BipartiteMatching {
    private final List<List<Integer>> adj = new ArrayList<>();
    private int[] match;

    /** @param numJobs jobs @param numWorkers workers */
    public BipartiteMatching(int numJobs, int numWorkers) {
        for (int i = 0; i < numJobs; i++) adj.add(new ArrayList<>());
        match = new int[numWorkers];
        Arrays.fill(match, -1);
    }

    public void addEdge(int job, int worker) { adj.get(job).add(worker); }

    /**
     * @return maximum number of jobs that can be matched
     */
    public int maxMatching() {
        int result = 0;

        for (int job = 0; job < adj.size(); job++) {
            boolean[] visited = new boolean[match.length];
            if (canMatch(job, visited)) result++;
        }

        return result;
    }

    private boolean canMatch(int job, boolean[] visited) {
        for (int worker : adj.get(job)) {
            if (!visited[worker]) {
                visited[worker] = true;
                // free worker, or the incumbent job can be reassigned
                if (match[worker] == -1 || canMatch(match[worker], visited)) {
                    match[worker] = job;
                    return true;
                }
            }
        }

        return false;
    }
}

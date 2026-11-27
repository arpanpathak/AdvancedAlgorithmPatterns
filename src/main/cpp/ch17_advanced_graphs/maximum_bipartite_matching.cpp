#include <vector>

class BipartiteMatching {
    std::vector<std::vector<int>> adj;      // job -> compatible workers
    std::vector<int> match;                 // worker -> job, -1 if free

    bool canMatch(int job, std::vector<bool>& visited) {
        for (int worker : adj[job]) {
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

public:
    /** @param numJobs jobs @param numWorkers workers */
    BipartiteMatching(int numJobs, int numWorkers)
        : adj(numJobs), match(numWorkers, -1) {}

    void addEdge(int job, int worker) { adj[job].push_back(worker); }

    /**
     * @return maximum number of jobs that can be matched
     */
    int maxMatching() {
        int result = 0;

        for (int job = 0; job < (int)adj.size(); job++) {
            std::vector<bool> visited(match.size(), false);
            if (canMatch(job, visited)) result++;
        }

        return result;
    }
};

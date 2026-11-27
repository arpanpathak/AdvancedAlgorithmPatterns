#include <vector>
#include <algorithm>

class MaximumProfitInJobScheduling {
public:
    /**
     * @param startTime the start time of each job
     * @param endTime   the end time of each job
     * @param profit    the profit of each job
     * @return          the maximum profit from non-overlapping jobs
     */
    int jobScheduling(const std::vector<int>& startTime,
                      const std::vector<int>& endTime,
                      const std::vector<int>& profit) {
        int n = (int)startTime.size();
        std::vector<std::array<int, 3>> jobs(n);

        for (int i = 0; i < n; i++) jobs[i] = {startTime[i], endTime[i], profit[i]};
        std::sort(jobs.begin(), jobs.end(), [](const auto& a, const auto& b) { return a[1] < b[1]; });

        std::vector<int> dp(n);
        dp[0] = jobs[0][2];

        for (int i = 1; i < n; i++) {
            dp[i] = dp[i - 1];                              // skip job i
            int prev = findLastNonOverlapping(jobs, i);     // binary search
            dp[i] = std::max(dp[i], jobs[i][2] + (prev == -1 ? 0 : dp[prev]));
        }

        return dp[n - 1];
    }

private:
    /**
     * @param jobs the jobs sorted by end time
     * @param i    the index of the job being scheduled
     * @return     the last index with jobs[idx][1] <= jobs[i][0], or -1
     */
    int findLastNonOverlapping(const std::vector<std::array<int, 3>>& jobs, int i) {
        int lo = 0, hi = i - 1, best = -1;

        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            if (jobs[mid][1] <= jobs[i][0]) { best = mid; lo = mid + 1; }
            else hi = mid - 1;
        }

        return best;
    }
};

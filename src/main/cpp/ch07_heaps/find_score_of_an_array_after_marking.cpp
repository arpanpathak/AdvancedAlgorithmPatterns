#include <queue>
#include <vector>

class FindScoreOfAnArrayAfterMarkingAllElements {
public:
    /**
     * @param nums input array
     * @return     the final score
     */
    long long findScore(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<bool> marked(n, false);

        auto cmp = [](const std::pair<int, int>& a, const std::pair<int, int>& b) {
            return a.first != b.first ? a.first > b.first : a.second > b.second;
        };
        std::priority_queue<std::pair<int, int>, std::vector<std::pair<int, int>>, decltype(cmp)> heap(cmp);

        for (int i = 0; i < n; i++) heap.push({nums[i], i});

        long long score = 0;

        while (!heap.empty()) {
            auto [value, idx] = heap.top(); heap.pop();
            if (marked[idx]) continue;

            score += value;
            marked[idx] = true;
            if (idx > 0) marked[idx - 1] = true;
            if (idx < n - 1) marked[idx + 1] = true;
        }

        return score;
    }
};

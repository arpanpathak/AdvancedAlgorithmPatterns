#include <vector>
#include <algorithm>
#include <unordered_map>

class CountOfSmallerNumbersAfterSelf {
    std::vector<int> tree;

    void update(int i, int delta) {
        while (i < (int)tree.size()) { tree[i] += delta; i += i & -i; }
    }

    int query(int i) {
        int sum = 0;

        while (i > 0) { sum += tree[i]; i -= i & -i; }
        return sum;
    }

public:
    /**
     * @param nums input array
     * @return     count of smaller elements to the right for each position
     */
    std::vector<int> countSmaller(std::vector<int>& nums) {
        std::vector<int> sorted = nums;
        std::sort(sorted.begin(), sorted.end());

        std::unordered_map<int, int> rank;
        int r = 1;

        for (int v : sorted) if (!rank.count(v)) rank[v] = r++;

        tree.assign(r, 0);
        std::vector<int> res(nums.size());

        for (int i = (int)nums.size() - 1; i >= 0; i--) {
            int rk = rank[nums[i]];
            res[i] = query(rk - 1);          // strictly smaller
            update(rk, 1);
        }

        return res;
    }
};

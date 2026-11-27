#include <set>
#include <vector>

class LongestIncreasingSubsequenceTreeSet {
public:
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    int lengthOfLIS(const std::vector<int>& nums) {
        std::set<int> tree;

        for (int num : nums) {
            auto it = tree.lower_bound(num);
            if (it != tree.end()) tree.erase(it);
            tree.insert(num);
        }

        return static_cast<int>(tree.size());
    }
};

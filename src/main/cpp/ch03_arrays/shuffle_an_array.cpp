#include <vector>
#include <random>

class Solution {
    std::vector<int> original;
    std::mt19937 rng;

public:
    Solution(std::vector<int>& nums) : original(nums), rng(std::random_device{}()) {}

    /**
     * @return the original array
     */
    std::vector<int> reset() { return original; }

    /**
     * @return a uniformly random permutation
     */
    std::vector<int> shuffle() {
        std::vector<int> a = original;

        for (int i = (int)a.size() - 1; i > 0; i--) {
            std::uniform_int_distribution<int> dist(0, i);
            int j = dist(rng);                 // uniform in [0, i]
            std::swap(a[i], a[j]);
        }

        return a;
    }
};

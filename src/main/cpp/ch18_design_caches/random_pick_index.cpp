#include <vector>
#include <unordered_map>
#include <cstdlib>

class RandomPickIndex {
    std::unordered_map<int, std::vector<int>> map;

public:
    RandomPickIndex(std::vector<int>& nums) {
        for (int i = 0; i < (int)nums.size(); i++) map[nums[i]].push_back(i);
    }

    /**
     * @param target search value
     * @return       a uniformly random matching index
     */
    int pick(int target) {
        auto& indices = map[target];
        return indices[rand() % indices.size()];
    }
};

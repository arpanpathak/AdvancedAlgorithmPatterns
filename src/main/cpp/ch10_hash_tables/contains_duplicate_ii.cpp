#include <unordered_map>
#include <vector>

class ContainsDuplicateII {
public:
    /**
     * @param nums input array
     * @param k    max allowed distance between equal values
     * @return     true iff some value repeats within distance k
     */
    bool containsNearbyDuplicate(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> map;               // value -> most recent index

        for (int i = 0; i < (int)nums.size(); i++) {
            if (map.count(nums[i]) && i - map[nums[i]] <= k) return true;
            map[nums[i]] = i;
        }

        return false;
    }
};

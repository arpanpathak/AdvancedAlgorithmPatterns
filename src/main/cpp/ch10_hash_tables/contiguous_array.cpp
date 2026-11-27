#include <vector>
#include <unordered_map>

class ContiguousArray {
public:
    /**
     * @param nums binary array
     * @return     longest balanced subarray length
     */
    int findMaxLength(std::vector<int>& nums) {
        std::unordered_map<int, int> map;
        map[0] = -1;
        int sum = 0, best = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            sum += nums[i] == 0 ? -1 : 1;

            if (map.count(sum)) best = std::max(best, i - map[sum]);
            else map[sum] = i;
        }

        return best;
    }
};

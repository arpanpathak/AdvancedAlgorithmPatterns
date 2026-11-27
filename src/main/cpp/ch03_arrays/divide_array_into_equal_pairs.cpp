#include <vector>
#include <unordered_set>

class DivideArrayIntoEqualPairs {
public:
    /**
     * @param nums input array (even length)
     * @return     true iff pairable
     */
    bool divideArray(std::vector<int>& nums) {
        std::unordered_set<int> unpaired;

        for (int num : nums) {
            if (!unpaired.insert(num).second) unpaired.erase(num);
        }

        return unpaired.empty();
    }
};

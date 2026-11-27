#include <vector>
#include <unordered_map>

class NumberOfGoodPairs {
public:
    /**
     * @param nums input array
     * @return     number of equal pairs
     */
    int numIdenticalPairs(std::vector<int>& nums) {
        int pairs = 0;
        std::unordered_map<int, int> counts;

        for (int num : nums) {
            pairs += counts[num];
            counts[num]++;
        }

        return pairs;
    }
};

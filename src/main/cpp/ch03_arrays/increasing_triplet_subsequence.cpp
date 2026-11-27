#include <vector>
#include <climits>

class IncreasingTripletSubsequence {
public:
    /**
     * @param nums input array
     * @return     true iff an increasing triplet exists
     */
    bool increasingTriplet(std::vector<int>& nums) {
        int smallest = INT_MAX, second = INT_MAX;

        for (int num : nums) {
            if (num <= smallest) smallest = num;
            else if (num <= second) second = num;
            else return true;
        }

        return false;
    }
};

#include <vector>
#include <unordered_map>
#include <algorithm>

class DegreeOfAnArray {
public:
    /**
     * @param nums input array
     * @return     smallest subarray with the array's degree
     */
    int findShortestSubArray(std::vector<int>& nums) {
        std::unordered_map<int, int> first, count;
        int degree = 0, length = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (!first.count(nums[i])) first[nums[i]] = i;
            int freq = ++count[nums[i]];

            if (freq > degree) {
                degree = freq;
                length = i - first[nums[i]] + 1;
            } else if (freq == degree) {
                length = std::min(length, i - first[nums[i]] + 1);
            }
        }

        return length;
    }
};

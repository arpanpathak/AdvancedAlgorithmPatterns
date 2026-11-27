#include <unordered_set>
#include <vector>

class LongestConsecutiveSequence {
public:
    /**
     * @param nums unsorted integer array
     * @return     length of the longest run of consecutive integers
     */
    int longestConsecutive(std::vector<int>& nums) {
        std::unordered_set<int> set(nums.begin(), nums.end());

        int maxLength = 0;

        for (int x : nums) {
            if (set.count(x - 1)) continue;      // x is mid-run: skip

            int length = 1;

            while (set.count(x + length)) length++;    // extend the run forward
            maxLength = std::max(maxLength, length);
        }

        return maxLength;
    }
};

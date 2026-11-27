#include <vector>

class TwoSumII {
public:
    /**
     * @param numbers the 1-indexed sorted array
     * @param target  the sum to find
     * @return        the 1-based indices [i, j] of the two numbers, or empty if none
     */
    std::vector<int> twoSum(const std::vector<int>& numbers, int target) {
        int start = 0, end = (int)numbers.size() - 1;

        while (start < end) {
            int sum = numbers[start] + numbers[end];
            if (sum == target) return {start + 1, end + 1};
            if (sum < target) start++;
            else end--;
        }

        return {};
    }
};

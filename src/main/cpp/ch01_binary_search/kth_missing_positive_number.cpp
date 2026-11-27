#include <vector>

class KthMissingPositiveNumber {
public:
    /**
     * @param arr the strictly increasing array of positive integers
     * @param k   the ordinal (1-based) of the missing positive integer to return
     * @return    the k-th missing positive integer
     */
    int findKthPositive(const std::vector<int>& arr, int k) {
        int left = 0, right = (int)arr.size();

        while (left < right) {
            int mid = left + (right - left) / 2;
            int missingCount = arr[mid] - (mid + 1);
            if (missingCount < k) left = mid + 1;
            else right = mid;
        }

        return left + k;
    }
};

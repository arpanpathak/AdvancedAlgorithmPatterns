#include <vector>

class MaximumAverageSubarray {
public:
    /**
     * @param nums input array
     * @param k    window size
     * @return     maximum average of any length-k subarray
     */
    double findMaxAverage(std::vector<int>& nums, int k) {
        double windowSum = 0;
        double maxAverage = -1e18;                       // not 0: negative windows must count

        for (int i = 0; i < (int)nums.size(); i++) {
            windowSum += nums[i];                        // the entering element

            if (i >= k - 1) {                            // window is full
                maxAverage = std::max(maxAverage, windowSum / k);
                windowSum -= nums[i - k + 1];            // the leaving element
            }
        }

        return maxAverage;
    }
};

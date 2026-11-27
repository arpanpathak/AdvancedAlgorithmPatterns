#include <deque>
#include <vector>

class SlidingWindowMaximum {
public:
    /**
     * @param nums input array
     * @param k    window size
     * @return     max of each length-k window
     */
    std::vector<int> maxSlidingWindow(std::vector<int>& nums, int k) {
        std::deque<int> dq;                        // indices, decreasing values
        std::vector<int> result;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (!dq.empty() && dq.front() <= i - k) dq.pop_front();    // expiry
            while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();  // dominance
            dq.push_back(i);

            if (i >= k - 1) result.push_back(nums[dq.front()]);        // window's max
        }

        return result;
    }
};

#include <functional>
#include <queue>
#include <unordered_map>
#include <vector>

class SlidingWindowMedianLazy {
    std::priority_queue<double> maxHeap;                    // smaller half (largest on top)
    std::priority_queue<double, std::vector<double>, std::greater<double>> minHeap;
    std::unordered_map<double, int> dead;                   // lazy-deletion counter

    void balance() {
        if (maxHeap.size() > minHeap.size() + 1) { minHeap.push(maxHeap.top()); maxHeap.pop(); }
        if (minHeap.size() > maxHeap.size()) { maxHeap.push(minHeap.top()); minHeap.pop(); }
    }

    void prune() {
        while (!maxHeap.empty() && dead[maxHeap.top()] > 0) { dead[maxHeap.top()]--; maxHeap.pop(); }
        while (!minHeap.empty() && dead[minHeap.top()] > 0) { dead[minHeap.top()]--; minHeap.pop(); }
    }

public:
    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    std::vector<double> medianSlidingWindow(std::vector<int>& nums, int k) {
        std::vector<double> result(nums.size() - k + 1);

        for (int i = 0; i < (int)nums.size(); i++) {
            if (maxHeap.empty() || nums[i] <= maxHeap.top()) maxHeap.push(nums[i]);
            else minHeap.push(nums[i]);
            balance();

            if (i >= k) dead[nums[i - k]]++;                 // mark dead

            prune();
            balance();                                       // pruning shifts sizes!

            if (i >= k - 1) {
                result[i - k + 1] = maxHeap.size() == minHeap.size()
                    ? (maxHeap.top() + minHeap.top()) / 2.0
                    : maxHeap.top();
            }
        }

        return result;
    }
};

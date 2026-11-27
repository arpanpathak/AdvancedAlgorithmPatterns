#include <queue>
#include <vector>

class MedianFinder {
    std::priority_queue<int> maxHeap;                          // smaller half (largest on top)
    std::priority_queue<int, std::vector<int>, std::greater<int>> minHeap;  // larger half

public:
    /**
     * @param num integer to add to the stream
     */
    void addNum(int num) {
        minHeap.push(num);                  // stage into the upper half
        maxHeap.push(minHeap.top());        // move its smallest into the lower half
        minHeap.pop();

        if (minHeap.size() < maxHeap.size()) {   // rebalance
            minHeap.push(maxHeap.top());
            maxHeap.pop();
        }
    }

    /**
     * @return the median of all numbers seen so far
     */
    double findMedian() {
        if (minHeap.size() > maxHeap.size()) {
            return minHeap.top();                // odd count
        }

        return (minHeap.top() + maxHeap.top()) / 2.0;   // even count
    }
};

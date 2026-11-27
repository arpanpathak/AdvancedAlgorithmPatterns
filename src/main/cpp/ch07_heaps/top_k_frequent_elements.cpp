#include <queue>
#include <unordered_map>
#include <vector>

class TopKFrequentElements {
public:
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements
     */
    std::vector<int> topKFrequent(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int num : nums) freq[num]++;                        // Phase 1: count

        // min-heap of (frequency, value): ordered by frequency
        auto cmp = [&](int a, int b) { return freq[a] > freq[b]; };
        std::priority_queue<int, std::vector<int>, decltype(cmp)> minHeap(cmp);

        for (auto& [num, _] : freq) {                            // Phase 2: keep top k
            minHeap.push(num);
            if ((int)minHeap.size() > k) minHeap.pop();          // evict the least frequent
        }

        std::vector<int> result;

        while (!minHeap.empty()) { result.push_back(minHeap.top()); minHeap.pop(); }
        return result;
    }
};

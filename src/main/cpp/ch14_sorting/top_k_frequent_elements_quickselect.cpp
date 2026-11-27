#include <cstdlib>
#include <unordered_map>
#include <vector>

class TopKFrequentElements {
    int partition(std::vector<int>& nums, int start, int end,
                  std::unordered_map<int, int>& freq) {
        int pivotIdx = start + std::rand() % (end - start + 1);     // random pivot
        std::swap(nums[pivotIdx], nums[end]);
        int pivot = freq[nums[end]];

        int i = start;

        for (int j = start; j < end; j++) {
            if (freq[nums[j]] >= pivot) std::swap(nums[i++], nums[j]);  // high frequency first
        }
        std::swap(nums[i], nums[end]);
        return i;
    }

public:
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements (any order)
     */
    std::vector<int> topKFrequent(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int x : nums) freq[x]++;                                // count frequencies

        std::vector<int> unique;

        for (auto& [v, _] : freq) unique.push_back(v);

        int start = 0, end = unique.size() - 1;

        while (start < end) {
            int pivotIndex = partition(unique, start, end, freq);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return std::vector<int>(unique.begin(), unique.begin() + k);  // the k most frequent
    }
};

#include <cstdlib>
#include <vector>

class KthLargestElement {
    int partition(std::vector<int>& nums, int left, int right) {
        int pivotIdx = left + std::rand() % (right - left + 1);   // random pivot
        std::swap(nums[pivotIdx], nums[right]);
        int pivot = nums[right];

        int i = left;

        for (int j = left; j < right; j++) {
            if (nums[j] <= pivot) std::swap(nums[i++], nums[j]);
        }
        std::swap(nums[i], nums[right]);            // pivot to its final spot
        return i;
    }

public:
    /**
     * @param nums input array
     * @param k    1-indexed rank (largest)
     * @return     the k-th largest element
     */
    int findKthLargest(std::vector<int>& nums, int k) {
        int left = 0, right = nums.size() - 1;
        int target = nums.size() - k;               // index of the k-th largest

        while (left <= right) {
            int pivotIndex = partition(nums, left, right);
            if (pivotIndex == target) return nums[pivotIndex];
            if (pivotIndex < target) left = pivotIndex + 1;
            else right = pivotIndex - 1;
        }

        return -1;
    }
};

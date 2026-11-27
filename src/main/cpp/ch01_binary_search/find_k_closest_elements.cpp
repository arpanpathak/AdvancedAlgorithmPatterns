#include <vector>

class FindKClosestElements {
public:
    /**
     * @param arr the sorted array to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    std::vector<int> findClosestElements(const std::vector<int>& arr, int k, int x) {
        int left = 0, right = (int)arr.size() - k;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (x - arr[mid] > arr[mid + k] - x) {
                left = mid + 1;
            } else {
                right = mid;
            }
        }

        return std::vector<int>(arr.begin() + left, arr.begin() + left + k);
    }
};

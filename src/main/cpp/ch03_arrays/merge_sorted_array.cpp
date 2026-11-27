#include <vector>

class MergeSortedArray {
public:
    /**
     * @param nums1 destination (length m+n, first m valid)
     * @param m     valid length of nums1
     * @param nums2 source (sorted)
     * @param n     length of nums2
     */
    void merge(std::vector<int>& nums1, int m, std::vector<int>& nums2, int n) {
        int x = m - 1, y = n - 1, ptr = m + n - 1;

        while (x >= 0 && y >= 0) {                       // fill from the back
            nums1[ptr--] = nums1[x] > nums2[y] ? nums1[x--] : nums2[y--];
        }

        while (y >= 0) {                                 // nums2 leftovers
            nums1[ptr--] = nums2[y--];
        }
    }
};

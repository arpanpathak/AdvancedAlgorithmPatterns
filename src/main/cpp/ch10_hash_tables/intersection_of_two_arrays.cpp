#include <vector>
#include <unordered_set>

class IntersectionOfTwoArrays {
public:
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      distinct common values
     */
    std::vector<int> intersection(std::vector<int>& nums1, std::vector<int>& nums2) {
        std::unordered_set<int> first(nums1.begin(), nums1.end());
        std::unordered_set<int> result;

        for (int num : nums2) {
            if (first.count(num)) result.insert(num);
        }

        return std::vector<int>(result.begin(), result.end());
    }
};

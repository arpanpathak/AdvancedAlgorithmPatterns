#include <vector>
#include <unordered_set>

class FindDifferenceOfTwoArrays {
public:
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      [only in 1, only in 2]
     */
    std::vector<std::vector<int>> findDifference(std::vector<int>& nums1, std::vector<int>& nums2) {
        std::unordered_set<int> s1(nums1.begin(), nums1.end());
        std::unordered_set<int> s2(nums2.begin(), nums2.end());

        std::vector<std::vector<int>> result(2);

        for (int n : s1) if (!s2.count(n)) result[0].push_back(n);
        for (int n : s2) if (!s1.count(n)) result[1].push_back(n);
        return result;
    }
};

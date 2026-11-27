#include <vector>
#include <climits>

class ValleyElement {
public:
    /**
     * @param nums the input array (boundaries treated as +infinity)
     * @return     the value of any valley element, or -1 if nums is empty
     */
    int findValleyElementBinary(const std::vector<int>& nums) {
        if (nums.empty()) return -1;
        int left = 0, right = (int)nums.size();

        while (left < right) {
            int mid = left + (right - left) / 2;
            int leftNeighbor  = mid > 0 ? nums[mid - 1] : INT_MAX;
            int rightNeighbor = mid < (int)nums.size() - 1 ? nums[mid + 1] : INT_MAX;
            if (nums[mid] < leftNeighbor && nums[mid] < rightNeighbor) return nums[mid];
            if (nums[mid] > rightNeighbor) left = mid + 1;
            else right = mid;
        }

        return -1;
    }
};

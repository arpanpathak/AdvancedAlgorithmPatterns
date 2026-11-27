#include <vector>

class FindTheDuplicateNumber {
public:
    /**
     * @param nums length n+1, values in [1, n], exactly one duplicate
     * @return     the duplicate value
     */
    int findDuplicate(std::vector<int>& nums) {
        int slow = nums[0], fast = nums[0];

        while (true) {                        // phase 1: meet inside the cycle
            slow = nums[slow];
            fast = nums[nums[fast]];
            if (slow == fast) break;
        }

        slow = nums[0];                       // phase 2: walk to the cycle entry

        while (slow != fast) {
            slow = nums[slow];
            fast = nums[fast];
        }

        return slow;
    }
};

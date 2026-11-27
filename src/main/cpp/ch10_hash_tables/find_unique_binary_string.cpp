#include <string>
#include <vector>

class FindUniqueBinaryString {
public:
    /**
     * @param nums n binary strings of length n
     * @return     a binary string not in nums
     */
    std::string findDifferentBinaryString(std::vector<std::string>& nums) {
        std::string result;

        for (int i = 0; i < (int)nums.size(); i++) {
            result += nums[i][i] == '0' ? '1' : '0';
        }

        return result;
    }
};

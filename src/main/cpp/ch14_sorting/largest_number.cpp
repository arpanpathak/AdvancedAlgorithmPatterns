#include <algorithm>
#include <string>
#include <vector>

class LargestNumber {
public:
    /**
     * @param nums non-negative integers
     * @return     the largest number formed by arranging them, as a string
     */
    std::string largestNumber(std::vector<int>& nums) {
        std::vector<std::string> strs;

        for (int x : nums) strs.push_back(std::to_string(x));

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        std::sort(strs.begin(), strs.end(),
                  [](const std::string& a, const std::string& b) { return a + b > b + a; });

        if (strs[0] == "0") return "0";         // all elements were zero
        std::string result;

        for (auto& s : strs) result += s;
        return result;
    }
};

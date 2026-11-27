#include <string>
#include <array>

class CustomSortString {
public:
    /**
     * @param order custom character order
     * @param s     string to sort
     * @return      s sorted by order
     */
    std::string customSortString(std::string order, std::string s) {
        std::array<int, 26> count{};

        for (char c : s) count[c - 'a']++;

        std::string result;

        for (char c : order) while (count[c - 'a']-- > 0) result += c;
        for (char c = 'a'; c <= 'z'; c++) while (count[c - 'a']-- > 0) result += c;
        return result;
    }
};

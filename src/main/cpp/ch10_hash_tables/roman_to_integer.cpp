#include <string>
#include <unordered_map>

class RomanToInteger {
    const std::unordered_map<char, int> VALUES = {
        {'I', 1}, {'V', 5}, {'X', 10}, {'L', 50},
        {'C', 100}, {'D', 500}, {'M', 1000}
    };

public:
    /**
     * @param s a valid Roman numeral
     * @return  the integer value
     */
    int romanToInt(std::string s) {
        int sum = 0;
        int prev = 0;

        for (int i = (int)s.size() - 1; i >= 0; i--) {  // right to left
            int cur = VALUES.at(s[i]);
            if (cur >= prev) sum += cur;               // normal: add
            else sum -= cur;                           // subtractive: subtract
            prev = cur;
        }

        return sum;
    }
};

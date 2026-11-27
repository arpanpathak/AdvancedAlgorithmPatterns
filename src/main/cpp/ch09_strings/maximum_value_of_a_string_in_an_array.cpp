#include <algorithm>
#include <string>
#include <vector>

class MaximumValueOfAStringIsAnArray {
public:
    int maximumValue(const std::vector<std::string>& strs) {
        int maxVal = 0;

        for (const std::string& s : strs) {
            maxVal = std::max(maxVal, evaluate(s));
        }

        return maxVal;
    }

private:
    int evaluate(const std::string& s) {
        int acc = 0;

        for (char c : s) {
            if (c < '0' || c > '9') {
                return static_cast<int>(s.size());
            }
            acc = acc * 10 + (c - '0');
        }

        return acc;
    }
};

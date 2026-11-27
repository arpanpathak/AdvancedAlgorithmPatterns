#include <string>
#include <algorithm>
#include <climits>

class NextGreaterElementIII {
public:
    /**
     * @param n input number
     * @return  next number with the same digits, or -1
     */
    int nextGreaterElement(int n) {
        std::string digits = std::to_string(n);

        int i = digits.size() - 2;

        while (i >= 0 && digits[i] >= digits[i + 1]) i--;
        if (i < 0) return -1;

        int j = digits.size() - 1;

        while (digits[j] <= digits[i]) j--;

        std::swap(digits[i], digits[j]);
        std::reverse(digits.begin() + i + 1, digits.end());

        long result = std::stol(digits);
        return result > INT_MAX ? -1 : (int)result;
    }
};

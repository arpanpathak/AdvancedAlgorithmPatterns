#include <string>
#include <cctype>

class ValidPalindrome {
public:
    /**
     * @param s input string
     * @return  true iff the alphanumerics mirror ignoring case
     */
    bool isPalindrome(std::string s) {
        int left = 0, right = s.size() - 1;

        while (left < right) {
            if (!std::isalnum(s[left])) { left++; }                 // skip invalid
            else if (!std::isalnum(s[right])) { right--; }          // skip invalid
            else if (std::tolower(s[left]) != std::tolower(s[right])) {
                return false;                                       // mismatch
            } else {
                left++; right--;
            }
        }

        return true;
    }
};

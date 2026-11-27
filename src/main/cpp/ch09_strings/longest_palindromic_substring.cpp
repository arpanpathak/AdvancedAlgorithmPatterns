#include <string>

class LongestPalindromicSubstring {
    int lo = 0, maxLen = 0;

    void expand(const std::string& s, int left, int right) {
        while (left >= 0 && right < (int)s.size() && s[left] == s[right]) {
            left--;
            right++;
        }
        if (right - left - 1 > maxLen) {          // length of the palindrome found
            maxLen = right - left - 1;
            lo = left + 1;
        }
    }

public:
    /**
     * @param s input string
     * @return  a longest palindromic substring
     */
    std::string longestPalindrome(std::string s) {
        if (s.size() < 2) return s;

        for (int i = 0; i < (int)s.size(); i++) {
            expand(s, i, i);         // odd length
            expand(s, i, i + 1);     // even length
        }

        return s.substr(lo, maxLen);
    }
};

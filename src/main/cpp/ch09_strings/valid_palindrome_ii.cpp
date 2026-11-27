#include <string>

class ValidPalindromeII {
    bool isPalindrome(std::string& s, int l, int r) {
        while (l < r) {
            if (s[l++] != s[r--]) return false;
        }

        return true;
    }

public:
    /**
     * @param s input string
     * @return  true iff one deletion can make it a palindrome
     */
    bool validPalindrome(std::string s) {
        int left = 0, right = s.size() - 1;

        while (left < right) {
            if (s[left] != s[right]) {
                return isPalindrome(s, left + 1, right) || isPalindrome(s, left, right - 1);
            }
            left++;
            right--;
        }

        return true;
    }
};

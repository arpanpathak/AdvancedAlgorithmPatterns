#include <string>

class BreakAPalindrome {
public:
    /**
     * @param palindrome input palindrome
     * @return           lexicographically smallest non-palindrome, or ""
     */
    std::string breakPalindrome(std::string palindrome) {
        if (palindrome.size() == 1) return "";

        for (int i = 0; i < (int)palindrome.size() / 2; i++) {
            if (palindrome[i] != 'a') {
                palindrome[i] = 'a';
                return palindrome;
            }
        }
        palindrome[palindrome.size() - 1] = 'b';
        return palindrome;
    }
};

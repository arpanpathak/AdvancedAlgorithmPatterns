#include <string>
#include <array>
#include <algorithm>

class DetermineIfTwoStringsAreClose {
public:
    /**
     * @param word1 first string
     * @param word2 second string
     * @return      true iff the strings are close
     */
    bool closeStrings(std::string word1, std::string word2) {
        std::array<int, 26> a{}, b{};

        for (char c : word1) a[c - 'a']++;
        for (char c : word2) b[c - 'a']++;

        for (int i = 0; i < 26; i++) {
            if ((a[i] == 0) != (b[i] == 0)) return false;      // char sets differ
        }

        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        return a == b;                                         // frequency multisets match
    }
};

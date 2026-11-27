#include <array>
#include <string>

class PermutationInString {
public:
    /**
     * @param s1 the pattern (letters to match)
     * @param s2 the string to search
     * @return   true iff s2 has a window that is a permutation of s1
     */
    bool checkInclusion(std::string s1, std::string s2) {
        std::array<int, 26> target{}; 
        std::array<int, 26> window{};

        for (char c : s1) target[c - 'a']++;

        for (int i = 0; i < (int)s2.size(); i++) {
            window[s2[i] - 'a']++;
            if (i >= (int)s1.size()) {
                window[s2[i - s1.size()] - 'a']--;   // leave the window
            }
            if (target == window) return true;       // anagram window found
        }

        return false;
    }
};

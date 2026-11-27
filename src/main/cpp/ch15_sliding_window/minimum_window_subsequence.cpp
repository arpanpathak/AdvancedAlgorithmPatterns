#include <string>
#include <climits>

class MinimumWindowSubsequence {
public:
    /**
     * @param s1 haystack
     * @param s2 needle (subsequence)
     * @return   shortest window or ""
     */
    std::string minWindow(std::string s1, std::string s2) {
        if (s2.size() > s1.size()) return "";

        int minStart = -1, minLength = INT_MAX;
        int i = 0, j = 0;

        while (i < (int)s1.size()) {
            if (s1[i] == s2[j]) {
                j++;

                if (j == (int)s2.size()) {
                    int end = i;
                    j--;

                    while (j >= 0) {
                        if (s1[i] == s2[j]) j--;
                        i--;
                    }
                    i++;
                    j = 0;

                    if (end - i + 1 < minLength) {
                        minLength = end - i + 1;
                        minStart = i;
                    }
                }
            }
            i++;
        }

        return minStart == -1 ? "" : s1.substr(minStart, minLength);
    }
};

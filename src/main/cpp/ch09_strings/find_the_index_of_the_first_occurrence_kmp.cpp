#include <string>
#include <vector>

class FindTheIndexOfTheFirstOccurrenceKmp {
    std::vector<int> buildLPS(const std::string& needle) {
        std::vector<int> lps(needle.size(), 0);
        int len = 0, i = 1;

        while (i < (int)needle.size()) {
            if (needle[i] == needle[len]) lps[i++] = ++len;
            else if (len != 0) len = lps[len - 1];
            else lps[i++] = 0;
        }

        return lps;
    }

public:
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    int strStr(std::string haystack, std::string needle) {
        if (needle.empty()) return 0;

        auto lps = buildLPS(needle);
        int i = 0, j = 0;

        while (i < (int)haystack.size()) {
            if (haystack[i] == needle[j]) { i++; j++; }
            else if (j > 0) j = lps[j - 1];              // fall back
            else i++;                                    // mismatch at the start

            if (j == (int)needle.size()) return i - j;   // pattern found
        }

        return -1;
    }
};

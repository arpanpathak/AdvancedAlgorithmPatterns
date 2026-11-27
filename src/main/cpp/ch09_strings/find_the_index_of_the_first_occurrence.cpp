#include <string>

class FindTheIndexOfTheFirstOccurrence {
    int charValue(char c) { return c - 'a'; }

    bool matches(const std::string& haystack, const std::string& needle, int start) {
        for (int j = 0; j < (int)needle.size(); j++) {
            if (haystack[start + j] != needle[j]) return false;
        }

        return true;
    }

public:
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    int strStr(std::string haystack, std::string needle) {
        if (needle.empty()) return 0;
        if (haystack.size() < needle.size()) return -1;

        const long long base = 26, mod = 1'000'000'007LL;
        int m = needle.size();
        long long target = 0, window = 0, power = 1;

        for (int i = 0; i < m; i++) {
            target = (target * base + charValue(needle[i])) % mod;
            window = (window * base + charValue(haystack[i])) % mod;
            if (i < m - 1) power = power * base % mod;
        }

        if (window == target && matches(haystack, needle, 0)) return 0;

        for (int i = m; i < (int)haystack.size(); i++) {
            window = (window - charValue(haystack[i - m]) * power % mod + mod) % mod;
            window = (window * base + charValue(haystack[i])) % mod;

            int start = i - m + 1;
            if (window == target && matches(haystack, needle, start)) return start;
        }

        return -1;
    }
};

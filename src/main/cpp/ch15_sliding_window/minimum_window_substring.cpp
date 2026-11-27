#include <string>
#include <unordered_map>

class MinimumWindowSubstring {
public:
    /**
     * @param s source string
     * @param t target characters
     * @return  minimum window of s containing all of t
     */
    std::string minWindow(std::string s, std::string t) {
        std::unordered_map<char, int> target;

        for (char c : t) target[c]++;

        std::unordered_map<char, int> window;
        int left = 0, formed = 0, minLen = INT_MAX, bestL = -1, bestR = -1;

        for (int right = 0; right < (int)s.size(); right++) {
            char c = s[right];
            window[c]++;
            if (window[c] == target[c]) formed++;       // crossed the target

            while (formed == (int)target.size()) {
                if (right - left + 1 < minLen) {
                    minLen = right - left + 1;
                    bestL = left; bestR = right;
                }
                char out = s[left];
                if (window[out] == target[out]) formed--;   // fell below
                window[out]--;
                left++;
            }
        }

        return bestL == -1 ? "" : s.substr(bestL, minLen);
    }
};

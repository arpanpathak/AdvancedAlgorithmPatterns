#include <string>
#include <unordered_set>

class UniqueSubstringWithEqualDigitFrequency {
public:
    /**
     * @param s digit string
     * @return  count of distinct balanced substrings
     */
    int equalDigitFrequency(std::string s) {
        int n = s.size();
        int prefix[n + 1][10] = {};

        for (int i = 1; i <= n; i++) {
            for (int d = 0; d < 10; d++) prefix[i][d] = prefix[i - 1][d];
            prefix[i][s[i - 1] - '0']++;
        }

        std::unordered_set<std::string> result;

        for (int start = 0; start < n; start++) {
            for (int end = start; end < n; end++) {
                int counts[10] = {};

                for (int d = 0; d < 10; d++) {
                    counts[d] = prefix[end + 1][d] - prefix[start][d];
                }

                int freq = -1;
                bool ok = true;

                for (int count : counts) {
                    if (count > 0) {
                        if (freq == -1) freq = count;
                        else if (freq != count) { ok = false; break; }
                    }
                }
                if (ok && freq != -1) result.insert(s.substr(start, end - start + 1));
            }
        }

        return result.size();
    }
};

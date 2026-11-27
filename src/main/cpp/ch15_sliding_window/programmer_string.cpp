#include <algorithm>
#include <climits>
#include <string>
#include <unordered_map>

class ProgrammerString {
public:
    int findNonProgrammerStringSections(const std::string& t) {
        std::unordered_map<char, int> targetFreq;

        for (char c : std::string("programmer")) {
            targetFreq[c]++;
        }

        std::unordered_map<char, int> windowFreq;
        int windowStart = 0;
        int sum = 0;

        for (int i = 0; i < static_cast<int>(t.size()); i++) {
            char ch = t[i];
            if (!targetFreq.count(ch)) {
                continue;
            }

            windowFreq[ch]++;
            int minWindowLength = INT_MAX;

            while (windowStart <= i && isMatched(targetFreq, windowFreq)) {
                minWindowLength = std::min(minWindowLength, i - windowStart + 1);

                char startChar = t[windowStart];
                auto it = windowFreq.find(startChar);
                if (it != windowFreq.end()) {
                    if (--(it->second) == 0) {
                        windowFreq.erase(it);
                    }
                }
                windowStart++;
            }

            if (minWindowLength != INT_MAX) {
                sum += minWindowLength;
                windowFreq.clear();
                windowStart = i + 1;
            }
        }

        return static_cast<int>(t.size()) - sum;
    }

private:
    bool isMatched(
        const std::unordered_map<char, int>& target,
        const std::unordered_map<char, int>& window
    ) {
        for (const auto& [ch, count] : target) {
            auto it = window.find(ch);
            if (it == window.end() || it->second < count) {
                return false;
            }
        }

        return true;
    }
};

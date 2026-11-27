#include <array>
#include <string>

class SmallestSubsequenceOfDistinctCharacters {
public:
    std::string smallestSubsequence(const std::string& s) {
        std::array<int, 26> lastIndex{};
        lastIndex.fill(-1);

        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            lastIndex[s[i] - 'a'] = i;
        }

        std::array<bool, 26> inStack{};
        std::string stack;

        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            char c = s[i];
            int idx = c - 'a';
            if (inStack[idx]) {
                continue;
            }

            while (!stack.empty() && stack.back() > c && lastIndex[stack.back() - 'a'] > i) {
                inStack[stack.back() - 'a'] = false;
                stack.pop_back();
            }

            stack.push_back(c);
            inStack[idx] = true;
        }

        return stack;
    }
};

#include <string>
#include <vector>

class RemoveDuplicateLetters {
public:
    /**
     * @param s input string
     * @return  smallest lexicographic result with each letter once
     */
    std::string removeDuplicateLetters(std::string s) {
        std::vector<int> last(26, -1);
        std::vector<bool> placed(26, false);
        std::string stack;

        for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;

        for (int i = 0; i < (int)s.size(); i++) {
            char c = s[i];
            if (placed[c - 'a']) continue;

            while (!stack.empty() && stack.back() > c && last[stack.back() - 'a'] > i) {
                placed[stack.back() - 'a'] = false;
                stack.pop_back();
            }

            stack.push_back(c);
            placed[c - 'a'] = true;
        }

        return stack;
    }
};

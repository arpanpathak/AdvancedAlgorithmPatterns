#include <algorithm>
#include <queue>
#include <string>
#include <vector>

class ReorganizeString {
public:
    /**
     * @param s input string
     * @return  rearrangement with no equal adjacent characters, or ""
     */
    std::string reorganizeString(std::string s) {
        std::vector<int> count(26, 0);

        for (char c : s) count[c - 'a']++;

        int maxCount = *std::max_element(count.begin(), count.end());
        if (maxCount > (int)(s.size() + 1) / 2) return "";   // pigeonhole: impossible

        auto cmp = [&](char a, char b) { return count[a - 'a'] < count[b - 'a']; };
        std::priority_queue<char, std::vector<char>, decltype(cmp)> heap(cmp);

        for (char c = 'a'; c <= 'z'; c++) if (count[c - 'a'] > 0) heap.push(c);

        std::string result;
        std::queue<char> wait;

        while (!heap.empty()) {
            char c = heap.top(); heap.pop();             // most frequent remaining
            result += c;
            count[c - 'a']--;

            wait.push(c);
            if (wait.size() > 1) {                       // cooldown of 1 expired
                char released = wait.front(); wait.pop();
                if (count[released - 'a'] > 0) heap.push(released);
            }
        }

        return result.size() == s.size() ? result : "";
    }
};

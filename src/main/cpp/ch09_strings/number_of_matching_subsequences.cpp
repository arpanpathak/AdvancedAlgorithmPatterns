#include <queue>
#include <string>
#include <vector>

class NumberOfMatchingSubsequences {
    struct State { int wordIndex, charIndex; };

public:
    /**
     * @param s     the string to match against
     * @param words candidate words
     * @return      number of words that are subsequences of s
     */
    int numMatchingSubseq(std::string s, std::vector<std::string>& words) {
        std::vector<std::queue<State>> waiting(26);

        for (int i = 0; i < (int)words.size(); i++) {   // bucket by first character
            if (!words[i].empty()) waiting[words[i][0] - 'a'].push({i, 0});
        }

        int count = 0;

        for (char c : s) {
            auto& bucket = waiting[c - 'a'];
            int size = bucket.size();                   // snapshot

            for (int k = 0; k < size; k++) {
                State st = bucket.front(); bucket.pop();
                int nextIdx = st.charIndex + 1;
                if (nextIdx == (int)words[st.wordIndex].size()) {
                    count++;                            // word fully matched
                } else {
                    char next = words[st.wordIndex][nextIdx];
                    waiting[next - 'a'].push({st.wordIndex, nextIdx});
                }
            }
        }

        return count;
    }
};

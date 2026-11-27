#include <string>

class IsSubsequence {
public:
    /**
     * @param s pattern
     * @param t haystack
     * @return  true iff s is a subsequence of t
     */
    bool isSubsequence(std::string s, std::string t) {
        int i = 0;

        for (int j = 0; j < (int)t.size() && i < (int)s.size(); j++) {
            if (s[i] == t[j]) i++;
        }

        return i == (int)s.size();
    }
};

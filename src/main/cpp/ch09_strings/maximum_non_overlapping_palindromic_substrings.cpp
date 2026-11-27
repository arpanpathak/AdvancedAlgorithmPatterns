#include <algorithm>
#include <string>

class MaximumNumberOfNonOverlappingPalindromicSubstring {
public:
    int maxPalindromes(const std::string& s, int k) {
        int count = 0;
        int n = static_cast<int>(s.size());
        int lastEnd = -1;

        for (int i = 0; i < n; i++) {
            int oddEnd = expandFromCenter(s, i, i, k, lastEnd);
            int evenEnd = expandFromCenter(s, i, i + 1, k, lastEnd);

            int endPos = -1;
            if (oddEnd != -1 && evenEnd != -1) {
                endPos = std::min(oddEnd, evenEnd);
            } else if (oddEnd != -1) {
                endPos = oddEnd;
            } else {
                endPos = evenEnd;
            }

            if (endPos != -1) {
                count++;
                lastEnd = endPos;
            }
        }

        return count;
    }

private:
    int expandFromCenter(const std::string& s, int left, int right, int k, int lastEnd) {
        int l = left;
        int r = right;
        int n = static_cast<int>(s.size());

        while (l >= 0 && l > lastEnd && r < n && s[l] == s[r]) {
            if (r - l + 1 >= k) {
                return r;
            }
            l--;
            r++;
        }

        return -1;
    }
};

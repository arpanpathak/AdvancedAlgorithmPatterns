#include <string>
#include <algorithm>

class MinimumDeletionsToMakeStringBalanced {
public:
    /**
     * @param s 'a'/'b' string
     * @return  min deletions
     */
    int minimumDeletions(std::string s) {
        int deletions = 0, bCount = 0;

        for (char c : s) {
            if (c == 'b') bCount++;
            else deletions = std::min(deletions + 1, bCount);
        }

        return deletions;
    }
};

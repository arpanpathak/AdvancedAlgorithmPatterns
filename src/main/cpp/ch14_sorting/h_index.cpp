#include <algorithm>
#include <vector>

class HIndex {
public:
    /**
     * @param citations citations[i] = citation count of paper i
     * @return         the h-index
     */
    int hIndex(std::vector<int>& citations) {
        std::sort(citations.begin(), citations.end(), std::greater<int>());   // descending

        for (int i = 0; i < (int)citations.size(); i++) {
            if (citations[i] < i + 1) return i;       // papers 0..i-1 met the bar
        }

        return citations.size();                      // every paper met the bar
    }
};

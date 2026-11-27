#include <string>
#include <vector>
#include <array>
#include <algorithm>

class PartitionLabels {
public:
    /**
     * @param s input string
     * @return  partition lengths
     */
    std::vector<int> partitionLabels(std::string s) {
        std::array<int, 26> last{};

        for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;

        std::vector<int> result;
        int start = 0, maxLast = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            maxLast = std::max(maxLast, last[s[i] - 'a']);

            if (i == maxLast) {
                result.push_back(i - start + 1);
                start = i + 1;
            }
        }

        return result;
    }
};

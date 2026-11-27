#include <string>
#include <unordered_set>

class ShortestWayToFormString {
public:
    /**
     * @param source source string
     * @param target target string
     * @return       min subsequence copies or -1
     */
    int shortestWay(std::string source, std::string target) {
        std::unordered_set<char> chars(source.begin(), source.end());

        for (char c : target) {
            if (!chars.count(c)) return -1;
        }

        int count = 0, ti = 0;

        while (ti < (int)target.size()) {
            count++;
            int si = 0;

            while (ti < (int)target.size() && si < (int)source.size()) {
                if (source[si] == target[ti]) ti++;
                si++;
            }
        }

        return count;
    }
};

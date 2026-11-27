#include <string>
#include <unordered_map>
#include <vector>

class GroupShiftedStrings {
    std::string key(const std::string& s) {
        std::string k;

        for (int i = 1; i < (int)s.size(); i++) {
            int gap = (s[i] - s[i - 1] + 26) % 26;
            k += std::to_string(gap) + "#";
        }

        return k;
    }

public:
    /**
     * @param strings input strings
     * @return        groups of shift-equivalent strings
     */
    std::vector<std::vector<std::string>> groupStrings(std::vector<std::string>& strings) {
        std::unordered_map<std::string, std::vector<std::string>> map;

        for (const std::string& s : strings) {
            map[key(s)].push_back(s);
        }

        std::vector<std::vector<std::string>> result;

        for (auto& [_, group] : map) result.push_back(group);
        return result;
    }
};

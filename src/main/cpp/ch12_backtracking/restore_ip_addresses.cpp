#include <string>
#include <vector>

class RestoreIPAddresses {
    void dfs(int i, const std::string& s, std::vector<std::string>& path,
             std::vector<std::string>& result) {
        if (path.size() == 4) {                          // four segments placed
            if (i == (int)s.size()) {                    // ...and all digits used: complete
                result.push_back(path[0] + "." + path[1] + "." + path[2] + "." + path[3]);
            }

            return;                                      // 4 segments but digits remain: prune
        }

        for (int len = 1; len <= 3; len++) {
            if (i + len > (int)s.size()) continue;
            std::string seg = s.substr(i, len);

            if ((seg.size() > 1 && seg[0] == '0') || std::stoi(seg) > 255) continue;

            path.push_back(seg);
            dfs(i + len, s, path, result);
            path.pop_back();                             // undo
        }
    }

public:
    /**
     * @param s digit string
     * @return  all valid IP addresses obtainable by inserting dots
     */
    std::vector<std::string> restoreIpAddresses(std::string s) {
        std::vector<std::string> result;
        std::vector<std::string> path;
        dfs(0, s, path, result);
        return result;
    }
};

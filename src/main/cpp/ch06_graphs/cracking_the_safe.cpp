#include <string>
#include <unordered_set>

class CrackingTheSafe {
    std::unordered_set<std::string> visited;
    std::string result;
    int k;

    void dfs(std::string prefix) {
        for (int i = 0; i < k; i++) {
            std::string next = prefix + char('0' + i);

            if (!visited.count(next)) {
                visited.insert(next);
                dfs(next.substr(1));
                result += char('0' + i);
            }
        }
    }

public:
    /**
     * @param n password length
     * @param k digit count
     * @return  shortest string with every password
     */
    std::string crackSafe(int n, int k) {
        this->k = k;
        result.clear();
        visited.clear();

        std::string start(n - 1, '0');
        dfs(start);
        return result + start;
    }
};

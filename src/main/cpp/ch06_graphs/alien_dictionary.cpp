#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class AlienDictionary {
    bool dfs(char node, std::unordered_map<char, std::unordered_set<char>>& graph,
             std::unordered_map<char, int>& state, std::string& result) {
        if (state[node] == 1) return false;      // cycle (1 = VISITING)
        if (state[node] == 2) return true;       // done
        state[node] = 1;

        for (char next : graph[node]) {
            if (!dfs(next, graph, state, result)) return false;
        }
        state[node] = 2;
        result += node;                          // post-order
        return true;
    }

public:
    /**
     * @param words words sorted by the alien alphabet
     * @return      a valid letter order, or "" if inconsistent
     */
    std::string alienOrder(std::vector<std::string>& words) {
        std::unordered_map<char, std::unordered_set<char>> graph;
        std::unordered_map<char, int> state;     // 0 not, 1 visiting, 2 done

        for (auto& w : words) for (char c : w) { graph[c]; state[c] = 0; }

        for (int i = 1; i < (int)words.size(); i++) {
            auto& a = words[i - 1]; auto& b = words[i];
            if (a.rfind(b, 0) == 0 && a.size() > b.size()) return "";   // prefix contradiction
            for (int j = 0; j < (int)std::min(a.size(), b.size()); j++) {
                if (a[j] != b[j]) { graph[a[j]].insert(b[j]); break; }
            }
        }

        std::string result;

        for (auto& [c, _] : state) {
            if (state[c] == 0 && !dfs(c, graph, state, result)) return "";
        }

        return result;
    }
};

#include <vector>
#include <string>
#include <algorithm>

class LongestPathWithDifferentAdjacentCharacters {
    std::vector<std::vector<int>> children;
    std::string s;
    int best = 1;

    int dfs(int node) {
        int maxDepth = 1;

        for (int child : children[node]) {
            int childDepth = dfs(child);

            if (s[child] != s[node]) {
                best = std::max(best, maxDepth + childDepth);
                maxDepth = std::max(maxDepth, childDepth + 1);
            }
        }

        return maxDepth;
    }

public:
    /**
     * @param parent parent array (-1 = root)
     * @param s      node characters
     * @return       longest path with differing adjacent chars
     */
    int longestPath(std::vector<int>& parent, std::string s) {
        this->s = s;
        children.assign(parent.size(), {});

        for (int i = 1; i < (int)parent.size(); i++) children[parent[i]].push_back(i);

        dfs(0);
        return best;
    }
};

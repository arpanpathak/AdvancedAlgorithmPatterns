#include <vector>

class NestedListWeightedSum {
    int dfs(std::vector<NestedInteger>& list, int depth) {
        int sum = 0;

        for (auto& element : list) {
            sum += element.isInteger()
                ? element.getInteger() * depth
                : dfs(element.getList(), depth + 1);
        }

        return sum;
    }

public:
    /**
     * @param nestedList nested integers
     * @return           depth-weighted sum
     */
    int depthSum(std::vector<NestedInteger>& nestedList) {
        return dfs(nestedList, 1);
    }
};

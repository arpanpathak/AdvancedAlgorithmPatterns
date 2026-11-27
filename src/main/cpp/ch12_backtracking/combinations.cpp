#include <vector>

class Combinations {
    int n, k;
    std::vector<std::vector<int>> result;

    void backtrack(int start, std::vector<int>& current) {
        if ((int)current.size() == k) {
            result.push_back(current);
            return;
        }

        for (int i = start; i <= n; i++) {
            current.push_back(i);
            backtrack(i + 1, current);
            current.pop_back();
        }
    }

public:
    /**
     * @param n upper bound
     * @param k combination size
     * @return  all k-combinations of 1..n
     */
    std::vector<std::vector<int>> combine(int n, int k) {
        this->n = n;
        this->k = k;
        backtrack(1, std::vector<int>());
        return result;
    }
};

#include <string>
#include <vector>

class MinimumOperationsToMoveAllBalls {
public:
    /**
     * @param boxes binary string
     * @return      moves per box
     */
    std::vector<int> minOperations(std::string boxes) {
        int n = boxes.size();
        std::vector<int> result(n, 0);

        int moves = 0, count = 0;

        for (int i = 0; i < n; i++) {
            result[i] += moves;
            if (boxes[i] == '1') count++;
            moves += count;
        }

        moves = 0;
        count = 0;

        for (int i = n - 1; i >= 0; i--) {
            result[i] += moves;
            if (boxes[i] == '1') count++;
            moves += count;
        }

        return result;
    }
};

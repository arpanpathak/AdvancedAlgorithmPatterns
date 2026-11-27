#include <vector>
#include <string>
#include <algorithm>

class MaximumLengthOfConcatenatedString {
    int best = 0;

    void backtrack(std::vector<std::string>& arr, int index, int mask, int length) {
        if (index == (int)arr.size()) {
            best = std::max(best, length);
            return;
        }

        backtrack(arr, index + 1, mask, length);

        int m = 0;
        bool ok = true;

        for (char c : arr[index]) {
            int bit = 1 << (c - 'a');
            if (m & bit) { ok = false; break; }
            m |= bit;
        }

        if (ok && !(mask & m)) {
            backtrack(arr, index + 1, mask | m, length + arr[index].size());
        }
    }

public:
    /**
     * @param arr strings
     * @return    longest unique-char concatenation
     */
    int maxLength(std::vector<std::string>& arr) {
        best = 0;
        backtrack(arr, 0, 0, 0);
        return best;
    }
};

#include <algorithm>
#include <set>
#include <vector>

class RussianDollEnvelopes {
public:
    /**
     * @param envelopes [width, height] pairs
     * @return         max number of nestable envelopes
     */
    int maxEnvelopes(std::vector<std::vector<int>>& envelopes) {
        std::sort(envelopes.begin(), envelopes.end(),
                  [](const auto& a, const auto& b) {
                      return a[0] != b[0] ? a[0] < b[0]      // width ascending
                                          : a[1] > b[1];     // height descending
                  });

        std::vector<int> tails;                              // patience-sorting tails

        for (auto& e : envelopes) {
            auto it = std::lower_bound(tails.begin(), tails.end(), e[1]);
            if (it == tails.end()) tails.push_back(e[1]);    // extends the longest sequence
            else *it = e[1];                                 // replaces a tail
        }

        return tails.size();
    }
};

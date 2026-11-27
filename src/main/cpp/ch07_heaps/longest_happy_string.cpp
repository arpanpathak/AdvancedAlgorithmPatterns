#include <queue>
#include <string>

class LongestHappyString {
public:
    /**
     * @param a count of 'a'
     * @param b count of 'b'
     * @param c count of 'c'
     * @return  the longest happy string
     */
    std::string longestDiverseString(int a, int b, int c) {
        auto cmp = [](auto& x, auto& y) { return x.second < y.second; };
        std::priority_queue<std::pair<char, int>,
            std::vector<std::pair<char, int>>, decltype(cmp)> pq(cmp);

        if (a) pq.push({'a', a});
        if (b) pq.push({'b', b});
        if (c) pq.push({'c', c});

        std::string result;
        char last = ' ';
        int run = 0;

        while (!pq.empty()) {
            auto [ch, cnt] = pq.top(); pq.pop();

            if (last == ch && run == 2) {
                if (pq.empty()) break;
                auto [alt, altCnt] = pq.top(); pq.pop();   // second-most frequent
                result += alt;
                last = alt;
                run = 1;
                if (altCnt > 1) pq.push({alt, altCnt - 1});
                pq.push({ch, cnt});                        // the blocked char returns
            } else {
                result += ch;
                if (cnt > 1) pq.push({ch, cnt - 1});
                if (last == ch) run++;
                else { last = ch; run = 1; }
            }
        }

        return result;
    }
};

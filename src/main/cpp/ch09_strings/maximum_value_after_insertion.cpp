#include <string>

class MaximumValueAfterInsertion {
public:
    /**
     * @param n number string
     * @param x digit to insert
     * @return  maximized string
     */
    std::string maxValue(std::string n, int x) {
        bool negative = n[0] == '-';
        char xc = '0' + x;

        int index = n.size();
        int start = negative ? 1 : 0;

        for (int i = start; i < (int)n.size(); i++) {
            bool better = negative ? n[i] > xc : n[i] < xc;
            if (better) { index = i; break; }
        }

        return n.substr(0, index) + xc + n.substr(index);
    }
};

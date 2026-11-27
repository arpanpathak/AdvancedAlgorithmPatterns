#include <string>

class CountAndSay {
public:
    /**
     * @param n term index (1-based)
     * @return  the n-th count-and-say term
     */
    std::string countAndSay(int n) {
        std::string result = "1";

        for (int step = 1; step < n; step++) {
            std::string next;
            int count = 1;

            for (int i = 1; i < (int)result.size(); i++) {
                if (result[i] == result[i - 1]) count++;
                else {
                    next += std::to_string(count) + result[i - 1];
                    count = 1;
                }
            }
            next += std::to_string(count) + result.back();   // flush the final run
            result = next;
        }

        return result;
    }
};

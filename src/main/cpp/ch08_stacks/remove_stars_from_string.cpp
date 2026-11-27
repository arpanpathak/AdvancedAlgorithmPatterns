#include <string>

class RemoveStarsFromString {
public:
    /**
     * @param s input string
     * @return  star-processed string
     */
    std::string removeStars(std::string s) {
        std::string result;

        for (char ch : s) {
            if (ch == '*') {
                if (!result.empty()) result.pop_back();
            } else {
                result += ch;
            }
        }

        return result;
    }
};

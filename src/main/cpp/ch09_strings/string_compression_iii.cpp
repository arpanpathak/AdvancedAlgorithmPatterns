#include <string>

class StringCompressionIII {
public:
    /**
     * @param word input string
     * @return     9-capped run-length encoding
     */
    std::string compressedString(std::string word) {
        std::string result;
        int i = 0;

        while (i < (int)word.size()) {
            char ch = word[i];
            int count = 0;

            while (i < (int)word.size() && word[i] == ch && count < 9) {
                i++;
                count++;
            }

            result += std::to_string(count);
            result += ch;
        }

        return result;
    }
};

#include <string>
#include <cctype>

class ValidWordAbbreviation {
public:
    /**
     * @param word full word
     * @param abbr abbreviation
     * @return     true iff valid
     */
    bool validWordAbbreviation(std::string word, std::string abbr) {
        int i = 0, j = 0;

        while (i < (int)word.size() && j < (int)abbr.size()) {
            if (std::isdigit(abbr[j])) {
                if (abbr[j] == '0') return false;

                int count = 0;

                while (j < (int)abbr.size() && std::isdigit(abbr[j])) {
                    count = count * 10 + (abbr[j] - '0');
                    j++;
                }
                i += count;
            } else {
                if (word[i] != abbr[j]) return false;
                i++;
                j++;
            }
        }

        return i == (int)word.size() && j == (int)abbr.size();
    }
};

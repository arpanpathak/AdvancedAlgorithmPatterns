#include <algorithm>
#include <sstream>
#include <string>
#include <vector>

class ReverseWordsInAString {
public:
    /**
     * @param s input string with words separated by spaces
     * @return  the words in reverse order, single-spaced
     */
    std::string reverseWords(std::string s) {
        std::istringstream in(s);                    // tokenizes on whitespace
        std::vector<std::string> words;
        std::string word;

        while (in >> word) words.push_back(word);

        std::reverse(words.begin(), words.end());    // reverse the word list

        std::string result;

        for (int i = 0; i < (int)words.size(); i++) {
            if (i > 0) result += ' ';
            result += words[i];
        }

        return result;
    }
};

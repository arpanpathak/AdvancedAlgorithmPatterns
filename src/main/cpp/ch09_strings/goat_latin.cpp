#include <string>
#include <vector>
#include <sstream>

class GoatLatin {
public:
    /**
     * @param sentence input sentence
     * @return         goat-latin transform
     */
    std::string toGoatLatin(std::string sentence) {
        std::istringstream iss(sentence);
        std::vector<std::string> words;
        std::string word;

        while (iss >> word) words.push_back(word);

        auto isVowel = [](char c) {
            c = std::tolower(c);
            return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u';
        };

        for (int i = 0; i < (int)words.size(); i++) {
            std::string w = words[i];
            if (!isVowel(w[0])) w = w.substr(1) + w[0];

            words[i] = w + "ma" + std::string(i + 1, 'a');
        }

        std::string result;

        for (int i = 0; i < (int)words.size(); i++) {
            if (i) result += ' ';
            result += words[i];
        }

        return result;
    }
};

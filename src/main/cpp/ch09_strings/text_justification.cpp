#include <string>
#include <vector>

class TextJustification {
    std::string justify(const std::vector<std::string>& words, int len, int max, bool last) {
        int spaces = max - len;
        int gaps = (int)words.size() - 1;

        if (last || gaps == 0) {
            std::string joined;

            for (int i = 0; i < (int)words.size(); i++) {
                if (i) joined += ' ';
                joined += words[i];
            }
            joined.append(max - joined.size(), ' ');
            return joined;
        }

        int base = spaces / gaps, extra = spaces % gaps;
        std::string result;

        for (int i = 0; i < (int)words.size(); i++) {
            result += words[i];
            if (i < gaps) result.append(base + (i < extra ? 1 : 0), ' ');
        }

        return result;
    }

public:
    /**
     * @param words    words to format
     * @param maxWidth line width
     * @return         justified lines
     */
    std::vector<std::string> fullJustify(std::vector<std::string>& words, int maxWidth) {
        std::vector<std::string> result;
        std::vector<std::string> line;
        int length = 0;

        for (const std::string& word : words) {
            if (length + (int)word.size() + (int)line.size() > maxWidth) {
                result.push_back(justify(line, length, maxWidth, false));
                line.clear();
                length = 0;
            }
            line.push_back(word);
            length += word.size();
        }
        result.push_back(justify(line, length, maxWidth, true));
        return result;
    }
};

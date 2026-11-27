#include <vector>
#include <string>

class StringCompression {
public:
    /**
     * @param chars character array
     * @return      compressed length (chars mutated in place)
     */
    int compress(std::vector<char>& chars) {
        int write = 0, i = 0;

        while (i < (int)chars.size()) {
            char ch = chars[i];
            int count = 0;

            while (i < (int)chars.size() && chars[i] == ch) { i++; count++; }

            chars[write++] = ch;
            if (count > 1) {
                for (char d : std::to_string(count)) chars[write++] = d;
            }
        }

        return write;
    }
};

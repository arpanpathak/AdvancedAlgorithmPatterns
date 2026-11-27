#include <string>

class FirstLetterToAppearTwice {
public:
    /**
     * @param s input string
     * @return  first repeated letter
     */
    char repeatedCharacter(std::string s) {
        int bits = 0;

        for (char c : s) {
            int bit = 1 << (c - 'a');

            if (bits & bit) return c;
            bits |= bit;
        }

        return ' ';
    }
};

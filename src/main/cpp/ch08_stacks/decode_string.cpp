#include <string>

class DecodeString {
    std::string s;
    int i = 0;

    std::string decode() {
        std::string result;

        while (i < (int)s.size() && s[i] != ']') {
            if (!std::isdigit(s[i])) {               // plain character: copy it
                result += s[i++];
            } else {                                 // digit: parse k, recurse into the brackets
                int k = 0;

                while (i < (int)s.size() && std::isdigit(s[i])) k = k * 10 + (s[i++] - '0');
                i++;                                 // skip '['
                std::string nested = decode();       // recursively decode the inside
                i++;                                 // skip ']'

                while (k--) result += nested;
            }
        }

        return result;
    }

public:
    /**
     * @param str encoded string
     * @return    decoded string
     */
    std::string decodeString(std::string str) {
        s = str;
        return decode();
    }
};

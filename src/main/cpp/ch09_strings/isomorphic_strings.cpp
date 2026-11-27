#include <string>
#include <unordered_map>

class IsomorphicStrings {
    /** @param s input string */
    std::string encode(const std::string& s) {
        std::unordered_map<char, int> map;
        std::string out;
        int code = 0;

        for (char c : s) {
            if (!map.count(c)) map[c] = code++;            // first sighting gets a fresh code
            out += std::to_string(map[c]) + " ";
        }

        return out;
    }

public:
    /**
     * @param s first string
     * @param t second string
     * @return  true iff the strings have identical substitution patterns
     */
    bool isIsomorphic(std::string s, std::string t) {
        return encode(s) == encode(t);
    }
};

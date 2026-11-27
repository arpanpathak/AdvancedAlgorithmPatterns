#include <string>
#include <numeric>

class GreatestCommonDivisorOfStrings {
public:
    /**
     * @param str1 first string
     * @param str2 second string
     * @return     largest common divisor string
     */
    std::string gcdOfStrings(std::string str1, std::string str2) {
        if (str1 + str2 != str2 + str1) return "";

        return str1.substr(0, std::gcd(str1.size(), str2.size()));
    }
};

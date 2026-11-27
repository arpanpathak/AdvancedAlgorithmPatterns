#include <string>
#include <climits>

class StringToIntegerAtoi {
public:
    /**
     * @param s input string
     * @return  parsed integer (clamped)
     */
    int myAtoi(std::string s) {
        int sign = 1, number = 0, i = 0;

        while (i < (int)s.size() && s[i] == ' ') i++;

        if (i < (int)s.size() && (s[i] == '+' || s[i] == '-')) {
            sign = s[i] == '-' ? -1 : 1;
            i++;
        }

        while (i < (int)s.size() && std::isdigit(s[i])) {
            int digit = s[i] - '0';

            if (number > INT_MAX / 10 ||
                (number == INT_MAX / 10 && digit > INT_MAX % 10)) {
                return sign == 1 ? INT_MAX : INT_MIN;
            }
            number = number * 10 + digit;
            i++;
        }

        return sign * number;
    }
};

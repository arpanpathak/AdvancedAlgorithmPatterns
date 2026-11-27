#include <string>

class IntegerToEnglishWords {
    const char* less20[20] = {"", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
        "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen",
        "Sixteen", "Seventeen", "Eighteen", "Nineteen"};
    const char* tens[10] = {"", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety"};
    const char* thousands[4] = {"", "Thousand", "Million", "Billion"};

    std::string dfs(int num) {
        if (num == 0) return "";
        if (num < 20) return less20[num];
        if (num < 100) return std::string(tens[num / 10]) + " " + less20[num % 10];
        return std::string(less20[num / 100]) + " Hundred " + dfs(num % 100);
    }

public:
    /**
     * @param num non-negative integer
     * @return    English words representation
     */
    std::string numberToWords(int num) {
        if (num == 0) return "Zero";

        std::string result;
        int i = 0;

        while (num > 0) {
            if (num % 1000 != 0) {
                result = dfs(num % 1000) + " " + thousands[i] + " " + result;
            }
            num /= 1000;
            i++;
        }
        // trim the trailing space
        while (!result.empty() && result.back() == ' ') result.pop_back();
        return result;
    }
};

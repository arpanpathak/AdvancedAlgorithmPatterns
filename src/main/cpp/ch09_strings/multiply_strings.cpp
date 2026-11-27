#include <string>
#include <vector>

class MultiplyStrings {
public:
    /**
     * @param num1 first number
     * @param num2 second number
     * @return     product string
     */
    std::string multiply(std::string num1, std::string num2) {
        if (num1 == "0" || num2 == "0") return "0";

        std::vector<int> result(num1.size() + num2.size(), 0);

        for (int i = num1.size() - 1; i >= 0; i--) {
            for (int j = num2.size() - 1; j >= 0; j--) {
                int product = (num1[i] - '0') * (num2[j] - '0');
                int sum = product + result[i + j + 1];

                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        std::string out;
        bool started = false;

        for (int d : result) {
            if (d != 0) started = true;
            if (started) out += char('0' + d);
        }

        return out.empty() ? "0" : out;
    }
};

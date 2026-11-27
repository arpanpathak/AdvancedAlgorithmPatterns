#include <string>

class RemoveAllAdjacentDuplicatesInString {
public:
    /**
     * @param s input string
     * @return  string after removing adjacent equal pairs
     */
    std::string removeDuplicates(std::string s) {
        std::string stack;

        for (char c : s) {
            if (!stack.empty() && stack.back() == c) stack.pop_back();
            else stack.push_back(c);
        }

        return stack;
    }
};

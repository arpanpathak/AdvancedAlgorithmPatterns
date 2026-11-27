#include <string>
#include <sstream>
#include <vector>

class SimplifyPath {
public:
    /**
     * @param path absolute path
     * @return     canonical path
     */
    std::string simplifyPath(std::string path) {
        std::vector<std::string> stack;
        std::string token;
        std::stringstream ss(path);

        while (std::getline(ss, token, '/')) {
            if (token.empty() || token == ".") continue;

            if (token == "..") {
                if (!stack.empty()) stack.pop_back();
            } else {
                stack.push_back(token);
            }
        }

        std::string result;

        for (auto& s : stack) result += "/" + s;
        return result.empty() ? "/" : result;
    }
};

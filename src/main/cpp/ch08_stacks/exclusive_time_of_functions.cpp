#include <vector>
#include <string>
#include <stack>

class ExclusiveTimeOfFunctions {
public:
    /**
     * @param n    function count
     * @param logs execution logs
     * @return     exclusive time per function
     */
    std::vector<int> exclusiveTime(int n, std::vector<std::string>& logs) {
        std::vector<int> result(n, 0);
        std::stack<int> stack;
        int prev = 0;

        for (const std::string& log : logs) {
            int firstColon = log.find(':');
            int lastColon = log.rfind(':');
            int id = std::stoi(log.substr(0, firstColon));
            bool isStart = log[firstColon + 1] == 's';
            int time = std::stoi(log.substr(lastColon + 1));

            if (isStart) {
                if (!stack.empty()) result[stack.top()] += time - prev;
                stack.push(id);
                prev = time;
            } else {
                result[id] += time - prev + 1;
                stack.pop();
                prev = time + 1;
            }
        }

        return result;
    }
};

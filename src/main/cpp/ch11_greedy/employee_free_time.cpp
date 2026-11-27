#include <vector>
#include <algorithm>

class EmployeeFreeTime {
public:
    /**
     * @param schedule per-employee busy intervals
     * @return         common free intervals
     */
    std::vector<std::vector<int>> employeeFreeTime(std::vector<std::vector<std::vector<int>>>& schedule) {
        std::vector<std::vector<int>> all;

        for (auto& emp : schedule)
            for (auto& iv : emp) all.push_back(iv);

        std::sort(all.begin(), all.end(), [](auto& a, auto& b) { return a[0] < b[0]; });

        std::vector<std::vector<int>> free;
        int prevEnd = all[0][1];

        for (int i = 1; i < (int)all.size(); i++) {
            int start = all[i][0], end = all[i][1];

            if (start > prevEnd) free.push_back({prevEnd, start});
            prevEnd = std::max(prevEnd, end);
        }

        return free;
    }
};

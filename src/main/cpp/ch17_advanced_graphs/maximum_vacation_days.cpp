#include <vector>
#include <algorithm>

class MaximumVacationDays {
    int solve(int city, int week, std::vector<std::vector<int>>& flights,
              std::vector<std::vector<int>>& days, std::vector<std::vector<int>>& memo) {
        if (week == (int)days[0].size()) return 0;
        if (memo[city][week] != -1) return memo[city][week];

        int best = 0;

        for (int next = 0; next < (int)flights.size(); next++) {
            if (city == next || flights[city][next]) {
                best = std::max(best, days[next][week] + solve(next, week + 1, flights, days, memo));
            }
        }

        return memo[city][week] = best;
    }

public:
    /**
     * @param flights adjacency matrix
     * @param days    days[city][week]
     * @return        max vacation days
     */
    int maxVacationDays(std::vector<std::vector<int>>& flights, std::vector<std::vector<int>>& days) {
        int cities = flights.size(), weeks = days[0].size();
        std::vector<std::vector<int>> memo(cities, std::vector<int>(weeks, -1));
        return solve(0, 0, flights, days, memo);
    }
};

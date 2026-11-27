#include <vector>
#include <array>

class MaximumPopulationYear {
public:
    /**
     * @param logs [birth, death] pairs
     * @return     earliest peak-population year
     */
    int maximumPopulation(std::vector<std::vector<int>>& logs) {
        std::array<int, 2051> delta{};

        for (auto& log : logs) {
            delta[log[0]]++;
            delta[log[1]]--;
        }

        int population = 0, best = 0, year = 1950;

        for (int y = 1950; y <= 2050; y++) {
            population += delta[y];
            if (population > best) { best = population; year = y; }
        }

        return year;
    }
};

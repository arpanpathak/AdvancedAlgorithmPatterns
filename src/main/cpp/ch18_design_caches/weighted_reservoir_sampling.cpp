#include <cmath>
#include <queue>
#include <random>
#include <string>
#include <vector>

class WeightedReservoirSampling {
    struct Event {
        std::string name;
        int weight;
        double key;
        bool operator>(const Event& o) const { return key > o.key; }
    };

public:
    /**
     * @param stream events as (item, weight)
     * @param k      reservoir size
     * @return       the sampled items
     */
    std::vector<std::string> sample(std::vector<std::pair<std::string, int>>& stream, int k) {
        std::priority_queue<Event, std::vector<Event>, std::greater<Event>> reservoir;
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<double> dist(0.0, 1.0);

        for (auto& [item, weight] : stream) {
            double key = std::pow(dist(gen), 1.0 / weight);    // K_i = U^(1/w)

            if ((int)reservoir.size() < k) {
                reservoir.push({item, weight, key});           // fill
            } else if (key > reservoir.top().key) {            // beat the threshold
                reservoir.pop();                               // evict the weakest
                reservoir.push({item, weight, key});           // admit
            }
        }

        std::vector<std::string> result;

        while (!reservoir.empty()) { result.push_back(reservoir.top().name); reservoir.pop(); }
        return result;
    }
};

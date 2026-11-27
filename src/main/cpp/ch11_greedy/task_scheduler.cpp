#include <algorithm>
#include <string>
#include <vector>

class TaskScheduler {
public:
    /**
     * @param tasks task types (each takes one unit)
     * @param n     minimum separation between identical tasks
     * @return      minimum total time (tasks + idle)
     */
    int leastInterval(std::vector<char>& tasks, int n) {
        int freq[26] = {0};

        for (char c : tasks) freq[c - 'A']++;

        int maxFreq = *std::max_element(freq, freq + 26);
        int maxCount = 0;

        for (int f : freq) if (f == maxFreq) maxCount++;

        return std::max((int)tasks.size(), (maxFreq - 1) * (n + 1) + maxCount);
    }
};

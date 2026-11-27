#include <unordered_map>
#include <stack>

class FreqStack {
    std::unordered_map<int, int> freq;
    std::unordered_map<int, std::stack<int>> groups;
    int maxFreq = 0;

public:
    /**
     * @param val value to push
     */
    void push(int val) {
        int count = ++freq[val];
        maxFreq = std::max(maxFreq, count);
        groups[count].push(val);
    }

    /**
     * @return the most frequent (most recent) element
     */
    int pop() {
        int value = groups[maxFreq].top();
        groups[maxFreq].pop();
        freq[value]--;

        if (groups[maxFreq].empty()) maxFreq--;
        return value;
    }
};

#include <unordered_map>
#include <set>

class NumberContainers {
    std::unordered_map<int, int> indexToNumber;
    std::unordered_map<int, std::set<int>> numberToIndices;

public:
    /**
     * @param index  position
     * @param number new value
     */
    void change(int index, int number) {
        if (indexToNumber.count(index)) {
            numberToIndices[indexToNumber[index]].erase(index);
        }

        indexToNumber[index] = number;
        numberToIndices[number].insert(index);
    }

    /**
     * @param number search value
     * @return       smallest index holding it or -1
     */
    int find(int number) {
        auto it = numberToIndices.find(number);
        if (it == numberToIndices.end() || it->second.empty()) return -1;
        return *it->second.begin();
    }
};

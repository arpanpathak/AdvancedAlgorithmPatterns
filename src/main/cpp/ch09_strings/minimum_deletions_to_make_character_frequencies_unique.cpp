#include <array>
#include <string>
#include <unordered_set>

class MinimumDeletionToMakeCharacterFrequenciesUnique {
public:
    int minDeletions(const std::string& s) {
        std::array<int, 26> freq{};

        for (char ch : s) {
            freq[static_cast<size_t>(ch - 'a')]++;
        }

        std::unordered_set<int> seen;
        int deletions = 0;

        for (int f : freq) {
            int currentFreq = f;

            while (currentFreq > 0 && !seen.insert(currentFreq).second) {
                currentFreq--;
                deletions++;
            }
        }

        return deletions;
    }
};

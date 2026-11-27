#include <vector>
#include <string>
#include <algorithm>

class RankTeamsByVotes {
public:
    /**
     * @param votes ranked votes
     * @return      final team order
     */
    std::string rankTeams(std::vector<std::string>& votes) {
        int n = votes[0].size();
        int count[26][26] = {};
        bool present[26] = {};

        for (auto& vote : votes) {
            for (int i = 0; i < n; i++) {
                int c = vote[i] - 'A';
                present[c] = true;
                count[c][i]++;
            }
        }

        std::string teams;

        for (int i = 0; i < 26; i++) if (present[i]) teams += (char)('A' + i);

        std::sort(teams.begin(), teams.end(), [&](char a, char b) {
            for (int i = 0; i < n; i++) {
                if (count[a - 'A'][i] != count[b - 'A'][i])
                    return count[a - 'A'][i] > count[b - 'A'][i];
            }

            return a < b;
        });

        return teams;
    }
};

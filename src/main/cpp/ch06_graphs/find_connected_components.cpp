#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <vector>

template <typename T>
std::vector<std::unordered_set<T>> findConnectedComponents(
    const std::unordered_map<T, std::vector<T>>& adjacencyList
) {
    std::unordered_set<T> visited;
    std::vector<std::unordered_set<T>> components;

    for (const auto& [start, _] : adjacencyList) {
        if (visited.count(start)) {
            continue;
        }

        std::unordered_set<T> component;
        std::queue<T> q;
        visited.insert(start);
        q.push(start);

        while (!q.empty()) {
            T node = q.front();
            q.pop();
            component.insert(node);

            auto it = adjacencyList.find(node);
            if (it == adjacencyList.end()) {
                continue;
            }

            for (const T& neighbor : it->second) {
                if (visited.insert(neighbor).second) {
                    q.push(neighbor);
                }
            }
        }

        components.push_back(std::move(component));
    }

    return components;
}

#include <string>
#include <unordered_map>

class FileSystem {
    std::unordered_map<std::string, int> map;

public:
    /**
     * @param path  absolute path
     * @param value assigned value
     * @return      true if created
     */
    bool createPath(std::string path, int value) {
        if (map.count(path) || path == "/") return false;

        size_t pos = path.rfind('/');
        std::string parent = path.substr(0, pos);

        if (!parent.empty() && !map.count(parent)) return false;

        map[path] = value;
        return true;
    }

    /**
     * @param path absolute path
     * @return     value or -1
     */
    int get(std::string path) {
        auto it = map.find(path);
        return it == map.end() ? -1 : it->second;
    }
};

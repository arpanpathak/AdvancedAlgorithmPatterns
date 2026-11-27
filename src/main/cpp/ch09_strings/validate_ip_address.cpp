#include <cctype>
#include <string>
#include <vector>

class ValidateIPAddress {
    bool isIPv4(const std::string& ip) {
        std::vector<std::string> parts;
        std::string cur;

        for (char c : ip) {
            if (c == '.') { parts.push_back(cur); cur.clear(); }
            else cur += c;
        }
        parts.push_back(cur);
        if (parts.size() != 4) return false;

        for (auto& p : parts) {
            if (p.empty() || p.size() > 3) return false;
            if (p.size() > 1 && p[0] == '0') return false;        // no leading zeros
            int value = 0;

            for (char c : p) {
                if (!std::isdigit(c)) return false;
                value = value * 10 + (c - '0');
            }
            if (value > 255) return false;
        }

        return true;
    }

    bool isIPv6(const std::string& ip) {
        std::vector<std::string> parts;
        std::string cur;

        for (char c : ip) {
            if (c == ':') { parts.push_back(cur); cur.clear(); }
            else cur += c;
        }
        parts.push_back(cur);
        if (parts.size() != 8) return false;

        for (auto& p : parts) {
            if (p.empty() || p.size() > 4) return false;
            for (char c : p) {
                bool hex = std::isdigit(c) || (std::tolower(c) >= 'a' && std::tolower(c) <= 'f');
                if (!hex) return false;
            }
        }

        return true;
    }

public:
    /**
     * @param queryIP candidate IP string
     * @return        "IPv4", "IPv6", or "Neither"
     */
    std::string validIPAddress(std::string queryIP) {
        if (isIPv4(queryIP)) return "IPv4";
        if (isIPv6(queryIP)) return "IPv6";
        return "Neither";
    }
};

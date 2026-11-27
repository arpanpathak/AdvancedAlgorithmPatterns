def valid_ip_address(query_ip: str) -> str:
    """
    @param query_ip: candidate IP string
    @return:         "IPv4", "IPv6", or "Neither"
    """
    def is_ipv4(ip: str) -> bool:
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for p in parts:
            if not p or not p.isdigit() or (len(p) > 1 and p[0] == "0"):
                return False
            if int(p) > 255:                 # int() also handles absurd lengths
                return False

        return True

    def is_ipv6(ip: str) -> bool:
        parts = ip.split(":")
        if len(parts) != 8:
            return False
        for p in parts:
            if not (1 <= len(p) <= 4):
                return False
            if not all(c.isdigit() or c.lower() in "abcdef" for c in p):
                return False

        return True

    if is_ipv4(query_ip):
        return "IPv4"
    if is_ipv6(query_ip):
        return "IPv6"

    return "Neither"

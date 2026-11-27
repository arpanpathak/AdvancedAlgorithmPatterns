class DecodeString:
    """@param s: encoded string"""

    def __init__(self):
        self.index = 0

    def decode_string(self, s: str) -> str:
        """@return: decoded string"""
        result = []

        while self.index < len(s) and s[self.index] != "]":
            ch = s[self.index]
            if not ch.isdigit():                 # plain character: copy it
                result.append(ch)
                self.index += 1
            else:                                # digit: parse k, recurse into the brackets
                k = 0

                while self.index < len(s) and s[self.index].isdigit():
                    k = k * 10 + int(s[self.index]); self.index += 1
                self.index += 1                  # skip '['
                nested = self.decode_string(s)   # recursively decode the inside
                self.index += 1                  # skip ']'
                result.append(nested * k)

        return "".join(result)

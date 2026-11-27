from typing import Optional

def max_sum_bst(root: Optional["TreeNode"]) -> int:
    max_sum = 0
    pos_inf = float("inf")
    neg_inf = float("-inf")

    def dfs(node: Optional["TreeNode"]) -> tuple[bool, int, float, float]:
        nonlocal max_sum
        if node is None:
            return True, 0, pos_inf, neg_inf

        l_bst, l_sum, l_min, l_max = dfs(node.left)
        r_bst, r_sum, r_min, r_max = dfs(node.right)

        if l_bst and r_bst and l_max < node.val < r_min:
            curr_sum = node.val + l_sum + r_sum
            if curr_sum > max_sum:
                max_sum = curr_sum

            return True, curr_sum, min(node.val, l_min), max(node.val, r_max)

        return False, 0, 0, 0

    dfs(root)
    return max_sum

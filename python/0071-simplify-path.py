# 71. Simplify Path
# https://leetcode.com/problems/simplify-path/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Split the path on slashes and walk the parts with a stack. Skip empty parts
#   and ".", pop on ".." when the stack has something, and push anything else.
#   Join the stack back with slashes after a leading one.
#
# Complexity: time O(n), space O(n)


class Solution:
    def simplifyPath(self, path: str) -> str:
        stack = []
        for part in path.split("/"):
            if part == "" or part == ".":
                continue
            if part == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(part)
        return "/" + "/".join(stack)

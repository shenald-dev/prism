"""
Automated Call-site Remediation Patch Generator.
Generates unified diff patches and applies fixes for contract invariant violations.
"""

import re
from pathlib import Path
from typing import List, Tuple

from prism.core.contracts import ContractViolation


class PatchGenerator:
    """Generates unified diff patches and applies call-site remediations."""

    @staticmethod
    def remediate_snippet(violation: ContractViolation) -> Tuple[str, str]:
        """Produce (original_line, replacement_line) for a violation snippet."""
        orig = violation.snippet.strip()
        callee = violation.callee_name
        call_pattern = re.compile(rf"((?:[A-Za-z_]\w*\.)*{re.escape(callee)}\s*\()")

        # Case 1: Unawaited coroutine call
        if "Unawaited coroutine" in violation.reason:
            already_awaited = re.search(
                rf"\bawait\s+(?:[A-Za-z_]\w*\.)*{re.escape(callee)}\s*\(",
                orig,
            )
            if not already_awaited and call_pattern.search(orig):
                repl = call_pattern.sub(r"await \1", orig, count=1)
                return orig, repl

        # Case 2: Awaiting synchronous function
        if "Awaiting synchronous function" in violation.reason:
            await_pattern = re.compile(
                rf"\bawait\s+((?:[A-Za-z_]\w*\.)*{re.escape(callee)}\s*\()"
            )
            if await_pattern.search(orig):
                repl = await_pattern.sub(r"\1", orig, count=1)
                return orig, repl

        return orig, orig

    @classmethod
    def generate_patch(cls, violations: List[ContractViolation], root_path: Path) -> str:
        """Generate a unified diff patch string for all resolvable violations."""
        diff_chunks = []

        for v in violations:
            caller_file = root_path / v.caller_file
            if not caller_file.is_file():
                continue

            orig_line, repl_line = cls.remediate_snippet(v)
            if orig_line == repl_line:
                continue

            rel_path = v.caller_file.replace("\\", "/")
            header = f"--- a/{rel_path}\n+++ b/{rel_path}\n@@ -{v.caller_line},1 +{v.caller_line},1 @@\n"
            chunk = f"{header}-  {orig_line}\n+  {repl_line}\n"
            diff_chunks.append(chunk)

        return "".join(diff_chunks)

    @classmethod
    def apply_fixes(cls, violations: List[ContractViolation], root_path: Path) -> int:
        """Directly modify the caller files to fix resolvable violations."""
        applied_count = 0

        for v in violations:
            caller_file = root_path / v.caller_file
            if not caller_file.is_file():
                continue

            orig_line, repl_line = cls.remediate_snippet(v)
            if orig_line == repl_line:
                continue

            try:
                content = caller_file.read_text(encoding="utf-8")
                lines = content.splitlines()
                if 1 <= v.caller_line <= len(lines):
                    current_line = lines[v.caller_line - 1]
                    if orig_line in current_line:
                        lines[v.caller_line - 1] = current_line.replace(orig_line, repl_line, 1)
                        caller_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
                        applied_count += 1
            except Exception:
                continue

        return applied_count

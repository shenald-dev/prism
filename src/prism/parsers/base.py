"""
Base representations for AST symbols, function signatures, call sites, and import mappings.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

TEST_DIR_NAMES = {"test", "tests", "__tests__"}
TEST_FILE_SUFFIXES = (
    "_test.py",
    ".test.ts",
    ".test.js",
    ".test.tsx",
    ".test.jsx",
    ".spec.ts",
    ".spec.js",
    ".spec.tsx",
    ".spec.jsx",
)


def is_test_file_path(file_path: str) -> bool:
    """Return True if file_path follows standard Python or JS/TS test conventions."""
    p = Path(file_path.replace("\\", "/"))
    if any(part.lower() in TEST_DIR_NAMES for part in p.parts[:-1]):
        return True
    name = p.name.lower()
    return name.startswith("test_") or name.endswith(TEST_FILE_SUFFIXES)


@dataclass
class Symbol:
    name: str
    kind: str  # "function", "async_function", "method", "class", "test"
    file_path: str
    line_number: int
    end_line_number: int
    params: List[str] = field(default_factory=list)
    posonly_params: List[str] = field(default_factory=list)
    kwonly_params: List[str] = field(default_factory=list)
    required_params: List[str] = field(default_factory=list)
    min_required_params: int = 0
    max_positional_params: Optional[int] = None
    has_varargs: bool = False
    has_kwargs: bool = False
    signature: str = ""
    docstring: Optional[str] = None
    is_test: bool = False
    is_async: bool = False
    return_type: Optional[str] = None
    parent_class: Optional[str] = None
    base_classes: List[str] = field(default_factory=list)

    @property
    def identifier(self) -> str:
        return f"{self.file_path}::{self.name}"

    def to_dict(self):
        return {
            "name": self.name,
            "kind": self.kind,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "end_line_number": self.end_line_number,
            "params": self.params,
            "posonly_params": self.posonly_params,
            "kwonly_params": self.kwonly_params,
            "required_params": self.required_params,
            "min_required_params": self.min_required_params,
            "max_positional_params": self.max_positional_params,
            "has_varargs": self.has_varargs,
            "has_kwargs": self.has_kwargs,
            "signature": self.signature,
            "is_test": self.is_test,
            "is_async": self.is_async,
            "return_type": self.return_type,
            "parent_class": self.parent_class,
            "base_classes": self.base_classes,
        }


@dataclass
class CallSite:
    caller_name: str
    callee_name: str
    file_path: str
    line_number: int
    args_count: int = 0
    kwargs_names: List[str] = field(default_factory=list)
    snippet: str = ""
    callee_module: Optional[str] = None
    is_method_call: bool = False
    is_awaited: bool = False

    @property
    def caller_identifier(self) -> str:
        return f"{self.file_path}::{self.caller_name}"

    def to_dict(self):
        return {
            "caller_name": self.caller_name,
            "callee_name": self.callee_name,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "args_count": self.args_count,
            "kwargs_names": self.kwargs_names,
            "snippet": self.snippet,
            "callee_module": self.callee_module,
            "is_method_call": self.is_method_call,
            "is_awaited": self.is_awaited,
        }


@dataclass
class ParsedFile:
    file_path: str
    symbols: List[Symbol] = field(default_factory=list)
    call_sites: List[CallSite] = field(default_factory=list)
    imports: Dict[str, str] = field(default_factory=dict)  # imported name/alias -> source module/file
    is_test_file: bool = False

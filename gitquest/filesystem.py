"""In-memory fake Linux filesystem used by the game engine.

Paths are absolute POSIX-style strings like ``/home/rookie/projects/acme-webapp``.
The filesystem is a pure data structure and never touches the real disk.
"""

from __future__ import annotations

from typing import Any, Dict, List


def _is_abs(path: str) -> bool:
    return path.startswith("/")


def normpath(path: str) -> str:
    """Normalize an absolute path. `..` is not allowed to escape the root."""
    parts: List[str] = []
    for part in path.split("/"):
        if part == "" or part == ".":
            continue
        if part == "..":
            if parts and parts[-1] != "..":
                parts.pop()
            continue
        parts.append(part)
    return "/" + "/".join(parts)


class FSNode:
    __slots__ = ("is_dir", "children", "content")

    def __init__(self, is_dir: bool, children: Dict[str, FSNode] | None = None,
                 content: str = ""):
        self.is_dir = is_dir
        self.children: Dict[str, FSNode] = children if children is not None else {}
        self.content = content if not is_dir else ""


class FileSystem:
    """A shallow, fully in-memory POSIX-like tree."""

    def __init__(self):
        self.root = FSNode(True)

    # -- internal helpers -------------------------------------------------

    def _node(self, path: str) -> FSNode | None:
        path = normpath(path)
        node = self.root
        for part in path.split("/"):
            if not part:
                continue
            if not node.is_dir:
                return None
            node = node.children.get(part)
            if node is None:
                return None
        return node

    def _parent_node(self, path: str) -> FSNode | None:
        path = normpath(path)
        parts = [p for p in path.split("/") if p]
        node = self.root
        for part in parts[:-1]:
            if not node.is_dir:
                return None
            node = node.children.get(part)
            if node is None:
                return None
        return node

    # -- public API --------------------------------------------------------

    def exists(self, path: str) -> bool:
        return self._node(path) is not None

    def is_dir(self, path: str) -> bool:
        node = self._node(path)
        return node is not None and node.is_dir

    def is_file(self, path: str) -> bool:
        node = self._node(path)
        return node is not None and not node.is_dir

    def read_file(self, path: str) -> str:
        node = self._node(path)
        if node is None or node.is_dir:
            raise FileNotFoundError(path)
        return node.content

    def write_file(self, path: str, content: str) -> None:
        path = normpath(path)
        parent = self._parent_node(path)
        if parent is None or not parent.is_dir:
            raise FileNotFoundError(path)
        name = path.split("/")[-1]
        existing = parent.children.get(name)
        if existing is not None and existing.is_dir:
            raise IsADirectoryError(path)
        parent.children[name] = FSNode(False, content=content)

    def append_file(self, path: str, text: str) -> None:
        path = normpath(path)
        node = self._node(path)
        if node is None:
            self.write_file(path, text)
            return
        if node.is_dir:
            raise IsADirectoryError(path)
        node.content += text

    def mkdir(self, path: str) -> None:
        """Create a directory. Idempotent. Raises if a *file* already exists."""
        path = normpath(path)
        parts = [p for p in path.split("/") if p]
        node = self.root
        for part in parts:
            next_node = node.children.get(part)
            if next_node is None:
                if not node.is_dir:
                    raise FileNotFoundError(path)
                next_node = FSNode(True)
                node.children[part] = next_node
            elif not next_node.is_dir:
                raise FileExistsError(path)
            node = next_node

    def remove_dir(self, path: str) -> None:
        path = normpath(path)
        parent = self._parent_node(path)
        if parent is None:
            raise FileNotFoundError(path)
        node = parent.children.get(path.split("/")[-1])
        if node is None or not node.is_dir:
            raise FileNotFoundError(path)
        del parent.children[path.split("/")[-1]]

    def rm(self, path: str) -> None:
        path = normpath(path)
        parent = self._parent_node(path)
        if parent is None:
            raise FileNotFoundError(path)
        name = path.split("/")[-1]
        node = parent.children.get(name)
        if node is None:
            raise FileNotFoundError(path)
        del parent.children[name]

    def listdir(self, path: str, include_hidden: bool = False) -> List[str]:
        path = normpath(path)
        node = self._node(path)
        if node is None:
            raise FileNotFoundError(path)
        if not node.is_dir:
            raise NotADirectoryError(path)
        names = []
        for name, child in node.children.items():
            if not include_hidden and name.startswith("."):
                continue
            names.append(name)
        return sorted(names)

    def readdir(self, path: str, include_hidden: bool = False) -> Dict[str, bool]:
        return {name: self._node(normpath(f"{path}/{name}")).is_dir
                for name in self.listdir(path, include_hidden)}

    def write_file_if_missing(self, path: str, content: str) -> None:
        if not self.exists(path):
            self.write_file(path, content)


# Small convenience alias used by the repository layer.
def normalize(path: str) -> str:
    return normpath(path)

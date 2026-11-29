"""
Project: cinephiles-tmdb-film
File: style_loader.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-28
"""

from sys import stderr
from typing import Optional, Iterator
from importlib.resources.abc import Traversable
from importlib.resources import files


class StyleLoader:
    _DEFAULT_STYLE_EXT: str = "qss"
    _DEFAULT_FILE_ENCODING: str = "utf-8"

    def __init__(self, module: str, ext: Optional[str] = None) -> None:
        """
        :param module: Dotted module string pointing to the resource root, similar to imports
        :param ext: (Optional) Target extension to match when loading stylesheets (default: qss)
        """
        self.__parent: Traversable = files(module)
        self.__ext: str = ext.strip().lstrip(".") if ext is not None else self._DEFAULT_STYLE_EXT

    def bundle_styles(self) -> str:
        """
        Bundles stylesheets in the specified stylesheet directory into one stylesheet

        Stylesheets are sorted lexicographically, making bundling deterministic.
        If no stylesheets are found or could be loaded, returns empty string.

        :return: Concatenation of all stylesheets present in the stylesheet directory
        """
        styles: list[str] = list(self.styles)
        if not styles: return str()
        return "\n".join(styles)

    @property
    def styles(self) -> Iterator[str]:
        """
        :return: Iterator over stylesheet content in each file
        """
        for stylesheet in sorted(self._walk(self.__parent), key = lambda p: p.name):
            if not stylesheet.name.endswith(f".{self.__ext}"): continue  # ignore non-stylesheets
            try:
                yield stylesheet.read_text(encoding = self._DEFAULT_FILE_ENCODING)
            except Exception as e:
                print(f"failed to load stylesheet '{stylesheet.name}': {e}", file = stderr)

    def _walk(self, node: Traversable) -> Iterator[Traversable]:  # rglob doesn't work on traversable
        for child in node.iterdir():
            if child.is_dir(): yield from self._walk(child)
            else: yield child

    @property
    def dir_path(self) -> Traversable:
        return self.__parent

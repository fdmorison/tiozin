from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Self

from ..exceptions import SchemaError

PATH_SEPARATOR = "."
ARRAY_MARKER = re.compile(r"\s*\[\s*(\d*)\s*\]\s*$")


class PropertyPath(tuple[str, ...]):
    """
    The path to a nested property, such as "friends.name".

    Accepts a dotted string or a sequence of names. No name can be empty.
    Use a sequence when a name has a dot in it.

    A name followed by "[]" marks an array, and "[N]" an array of at most N
    items, such as "friends[].name" or "friends[10].name". The names do not
    keep the brackets.

    Examples:

        ```python
        PropertyPath("friends.name")
        # ('friends', 'name')

        PropertyPath(["address", "zip.code"])
        # ('address', 'zip.code')

        PropertyPath("friends..name")
        # SchemaError: Invalid property path `friends..name`
        ```
    """

    arrays: dict[int, int | None]

    def __new__(cls, path: str | Iterable[str]) -> Self:
        names = tuple(path.split(PATH_SEPARATOR)) if isinstance(path, str) else tuple(path)
        plain_names = tuple(ARRAY_MARKER.sub("", name) for name in names)

        SchemaError.raise_if(
            not plain_names or not all(plain_names),
            f"Invalid property path `{path}`",
        ).raise_if(
            any("[" in name or "]" in name for name in plain_names),
            f"Invalid array marker in property path `{path}`",
        )

        instance = super().__new__(cls, plain_names)
        instance.arrays = {
            index: int(match[1]) if match[1] else None
            for index, name in enumerate(names)
            if (match := ARRAY_MARKER.search(name))
        }
        return instance

    def is_array(self, index: int) -> bool:
        """
        Whether the name at the given position was followed by "[]" or "[N]".

        Examples:

            ```python
            PropertyPath("friends[].name").is_array(0)
            # True
            ```
        """
        return index in self.arrays

    def max_items(self, index: int) -> int | None:
        """
        The N of the name at the given position followed by "[N]", or None.

        Examples:

            ```python
            PropertyPath("friends[10].name").max_items(0)
            # 10
            ```
        """
        return self.arrays.get(index)

    @property
    def parents(self) -> tuple[str, ...]:
        """
        The path without its last name.

        Examples:

            ```python
            PropertyPath("profile.address.city").parents
            # ('profile', 'address')

            PropertyPath("name").parents
            # ()
            ```
        """
        return self[:-1]

    @property
    def name(self) -> str:
        """
        The last name of the path.

        Examples:

            ```python
            PropertyPath("profile.address.city").name
            # 'city'
            ```
        """
        return self[-1]

    def __str__(self) -> str:
        return PATH_SEPARATOR.join(self)

from __future__ import annotations

from collections.abc import Sequence
from fnmatch import fnmatchcase

from tiozin.utils import default

GLOBSTAR = "**"


def glob_match(names: Sequence[str], globs: Sequence[str], case_sensitive: bool = None) -> bool:
    """
    Whether the names of a path match the names of a glob pattern. "**"
    matches zero or more names, and any other glob matches exactly one name.
    Matching is case-sensitive unless `case_sensitive` is False.

    Examples:

        ```python
        glob_match(["payload", "a", "name"], ["payload", "**", "name"])
        # True
        ```
    """
    case_sensitive = default(case_sensitive, True)

    if not case_sensitive:
        names = [name.casefold() for name in names]
        globs = [glob.casefold() for glob in globs]

    if not globs:
        return not names

    if globs[0] == GLOBSTAR:
        return any(glob_match(names[index:], globs[1:]) for index in range(len(names) + 1))

    if not names:
        return False

    return fnmatchcase(names[0], globs[0]) and glob_match(names[1:], globs[1:])

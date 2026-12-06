from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pygments.styles import get_all_styles
from rich.console import Console
from rich.syntax import RICH_SYNTAX_THEMES, Syntax

from tiozin.utils import as_list, default, dump_yaml

from ..exceptions import SchemaError
from ..utils import SchemaYamlLexer
from .element import DEFAULT_THEME, TERMINAL_BACKGROUND

if TYPE_CHECKING:
    from .property import SchemaProperty


class SchemaProperties(dict[str, "SchemaProperty"]):
    """
    Properties by their full path, such as "friends.name", as returned by
    `find` and the `find_*` methods.

    It is a dict, so it works anywhere a dict does. Its methods act on every
    property at once, and the ones that change them return the collection, so
    calls can be chained.

    Examples:

        ```python
        schema.find_fields_classified_as("pii").require().show()
        ```
    """

    def describe(self, description: str | None) -> Self:
        """
        Sets the description of every property.

        Examples:

            ```python
            schema.find_undocumented_fields().describe("TODO").show()
            ```
        """
        for property in self.values():
            property.description = description
        return self

    def classify(self, classification: str | None) -> Self:
        """
        Sets the classification of every property, such as "pii".

        Examples:

            ```python
            schema.find_primary_keys().classify("restricted")
            ```
        """
        for property in self.values():
            property.classification = classification
        return self

    def set_tags(self, tags: str | list[str] | None) -> Self:
        """
        Replaces the tags of every property. Each property gets its own copy
        of the tags.

        Examples:

            ```python
            schema.find_fields_classified_as("pii").set_tags("gdpr")
            ```
        """
        for property in self.values():
            property.tags = None if tags is None else list(as_list(tags))
        return self

    def add_tags(self, tags: str | list[str]) -> Self:
        """
        Adds the tags to every property, after the tags it already has. A tag
        the property already has is not added again.

        Examples:

            ```python
            schema.find_fields_classified_as("pii").add_tags("gdpr").show()
            schema.find_primary_keys().add_tags(["key", "immutable"])
            ```
        """
        for property in self.values():
            current = property.tags or []
            property.tags = [*current, *(tag for tag in as_list(tags) if tag not in current)]
        return self

    def require(self) -> Self:
        """
        Marks every property as required.

        Examples:

            ```python
            schema.find_primary_keys().require()
            ```
        """
        for property in self.values():
            property.require()
        return self

    def optional(self) -> Self:
        """
        Marks every property as optional, except primary keys.

        Examples:

            ```python
            schema.find_undocumented_fields().optional()
            ```
        """
        for property in self.values():
            if not property.primaryKey:
                property.optional()
        return self

    def to_string(self) -> Self:
        """
        Sets the logical type of every property to a string with no length limit.

        Examples:

            ```python
            schema.find_partition_columns().to_string().show()
            ```
        """
        for property in self.values():
            property.to_string()
        return self

    def show(self, theme: str = None) -> None:
        """
        Prints the properties as colored YAML, each under its full path.

        The theme is the name of any Pygments style, such as "dracula" or
        "nord". It is "solarized-dark" by default.

        Raises SchemaError if the theme does not exist.

        Examples:

            ```python
            schema.find_primary_keys().show()
            schema.find_required_fields().show("dracula")
            ```
        """
        theme = default(theme, DEFAULT_THEME)

        SchemaError.raise_if_not_in(
            theme,
            [*RICH_SYNTAX_THEMES, *get_all_styles()],
        )

        yaml = Syntax(
            dump_yaml(
                {
                    path: property.model_dump(mode="json", exclude_unset=True)
                    for path, property in self.items()
                }
            ),
            SchemaYamlLexer(),
            theme=theme,
            background_color=TERMINAL_BACKGROUND,
        )
        Console().print(yaml)

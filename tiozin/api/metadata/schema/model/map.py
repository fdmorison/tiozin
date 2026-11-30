from __future__ import annotations

from typing import TYPE_CHECKING

import pydantic as pyd

from .model import Model

if TYPE_CHECKING:
    from .property import SchemaProperty


class Map(Model):
    """
    The key and the value of a map property.

    Each side is a `SchemaProperty` without a name. `Schema.map` builds one for you.

    Examples:

        ```python
        SchemaProperty(
            name="scores",
            logicalType="map",
            map=Map(
                key=SchemaProperty(logicalType="string"),
                value=SchemaProperty(logicalType="integer"),
            ),
        )

        schema.map("scores", value="integer")
        ```
    """

    key: SchemaProperty | None = pyd.Field(
        None,
        description="Definition of the keys of the map.",
    )
    value: SchemaProperty | None = pyd.Field(
        None,
        description="Definition of the values of the map.",
    )

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pydantic as pyd

from tiozin.utils import default

from .enums import LogicalType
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

    key: SchemaProperty = pyd.Field(
        description="Definition of the keys of the map.",
    )
    value: SchemaProperty = pyd.Field(
        description="Definition of the values of the map.",
    )

    @pyd.model_validator(mode="before")
    @classmethod
    def has_key_and_value(cls, data: Any) -> Any:
        """
        Defaults the key and the value to string when they are not given.

        Examples:

            ```python
            Map(value={"logicalType": "integer"}).key
            # SchemaProperty(logicalType='string')
            ```
        """
        if not isinstance(data, dict):
            return data

        return {
            **data,
            "key": default(data.get("key"), {"logicalType": LogicalType.STRING}),
            "value": default(data.get("value"), {"logicalType": LogicalType.STRING}),
        }

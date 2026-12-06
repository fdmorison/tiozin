from __future__ import annotations

import warnings
from collections.abc import Iterable
from typing import Any, ClassVar, Self, TypeAlias, Unpack

import pydantic as pyd

from tiozin import config
from tiozin.utils import as_list, default

from ..exceptions import PropertyNotFoundError, SchemaError
from ..typehint import BasePropertyKwargs
from ..utils import GLOBSTAR, glob_match
from .classification_terms import (
    PII_TERMS,
    PII_WHOLE_NAMES,
    SENSITIVE_TERMS,
    SENSITIVE_WHOLE_NAMES,
    has_term,
)
from .element import Element
from .enum_value import EnumValue
from .enums import (
    Case,
    DistanceMetric,
    IntegerFormat,
    LogicalType,
    NumberFormat,
    SemanticType,
    TiozinClassification,
    TiozinCustomProperty,
    TiozinLogicalType,
    TiozinTimeUnit,
    TypeField,
    TypeName,
    VectorElementType,
)
from .map import Map
from .options import (
    ArrayOptions,
    DateOptions,
    IntegerOptions,
    LogicalTypeOptions,
    NumberOptions,
    ObjectOptions,
    StringOptions,
    TimestampOptions,
    VectorOptions,
)
from .path import PATH_SEPARATOR, PropertyPath
from .properties import SchemaProperties
from .relationship import Relationship

NO_POSITION = -1

CONSTRAINT_ATTRIBUTES = {
    "primaryKey",
    "primaryKeyPosition",
    "unique",
    "partitioned",
    "partitionKeyPosition",
}

TYPE_NAMES = (*LogicalType, *TiozinLogicalType)

OPTIONS_BY_LOGICAL_TYPE = {
    LogicalType.STRING: StringOptions,
    LogicalType.DATE: DateOptions,
    LogicalType.TIMESTAMP: TimestampOptions,
    LogicalType.TIME: TimestampOptions,
    LogicalType.INTEGER: IntegerOptions,
    LogicalType.NUMBER: NumberOptions,
    LogicalType.OBJECT: ObjectOptions,
    LogicalType.ARRAY: ArrayOptions,
    LogicalType.VECTOR: VectorOptions,
}


class SchemaProperty(Element):
    """
    A property of an Open Data Contract Standard schema.

    Nested properties live in `properties` for objects, in `items` for arrays
    and in `map.value` for maps. Navigation goes through arrays and maps, so
    the children of an array of objects are the properties of its elements.

    Siblings cannot share a name. Names are case-sensitive.

    Editing methods change the property in place and return it, so calls can
    be chained.

    Find nested properties with a dotted path, as in a schema.

    Examples:

        ```python
        address = SchemaProperty(
            name="address",
            logicalType="object",
            properties=[
                SchemaProperty(name="city", logicalType="string", required=True),
                SchemaProperty(name="zip_code", logicalType="string"),
            ],
        )

        friends = SchemaProperty(
            name="friends",
            logicalType="array",
            items=SchemaProperty(
                logicalType="object",
                properties=[SchemaProperty(name="name", logicalType="string")],
            ),
        )
        friends["name"].logicalType
        # 'string'

        "CITY" in address
        # True
        ```
    """

    custom_fields: ClassVar[tuple[str, ...]] = (
        *Element.custom_fields,
        TiozinCustomProperty.BINARY,
        TiozinCustomProperty.PRECISION,
        TiozinCustomProperty.SCALE,
        TiozinCustomProperty.TYPE_SIZE,
        TiozinCustomProperty.TIME_UNIT,
    )

    logicalTypeOptions: pyd.SerializeAsAny[LogicalTypeOptions] | None = pyd.Field(
        None,
        description="Extra details about the logical type, such as a length or a range.",
    )
    required: bool = pyd.Field(
        False,
        description="Whether the property must always have a value.",
    )
    unique: bool = pyd.Field(
        False,
        description="Whether every value of the property is different from the others.",
    )
    primaryKey: bool | None = pyd.Field(
        None,
        description="Whether the property is part of the primary key.",
    )
    primaryKeyPosition: int = pyd.Field(
        NO_POSITION,
        description="Position of the property in the primary key, starting at 1.",
    )
    partitioned: bool = pyd.Field(
        False,
        description="Whether the data is partitioned by the property.",
    )
    partitionKeyPosition: int = pyd.Field(
        NO_POSITION,
        description="Position of the property in the partition key, starting at 1.",
    )
    semanticType: SemanticType = pyd.Field(
        SemanticType.COLUMN,
        description="Role of the property in the data model: column, measure or dimension.",
    )
    classification: str | None = pyd.Field(
        None,
        description="How sensitive the property is, such as public, restricted or pii.",
    )
    criticalDataElement: bool = pyd.Field(
        False,
        description="Whether the property is a critical data element.",
    )
    encryptedName: str | None = pyd.Field(
        None,
        description="Name of the property that holds the encrypted value of this one.",
    )
    transformSourceObjects: list[str] | None = pyd.Field(
        None,
        description="Objects the property is computed from.",
    )
    transformLogic: str | None = pyd.Field(
        None,
        description="Logic that computes the property.",
    )
    transformDescription: str | None = pyd.Field(
        None,
        description="What the logic that computes the property does.",
    )
    examples: list[Any] | None = pyd.Field(
        None,
        description="Sample values of the property.",
    )
    enum: list[EnumValue] | None = pyd.Field(
        None,
        min_length=1,
        description="Values the property is allowed to have.",
    )
    properties: list[SchemaProperty] | None = pyd.Field(
        None,
        description="Nested properties of an object.",
    )
    items: SchemaProperty | None = pyd.Field(
        None,
        description="Definition of the items of an array.",
    )
    map: Map | None = pyd.Field(
        None,
        description="Definition of the keys and the values of a map.",
    )
    binary: bool | None = pyd.Field(
        None,
        exclude=True,
        description=(
            "Whether a string holds raw bytes, which the standard has no logical type for. "
            "A Tiozin convention, written as the `binary` custom property, and left out "
            "when not set."
        ),
    )
    precision: int | None = pyd.Field(
        None,
        ge=1,
        exclude=True,
        description=(
            "Number of digits of a decimal number. A Tiozin convention, written as the "
            "`precision` custom property, and left out when not set."
        ),
    )
    scale: int | None = pyd.Field(
        None,
        ge=0,
        exclude=True,
        description=(
            "Number of digits after the point of a decimal number. A Tiozin convention, "
            "written as the `scale` custom property, and left out when not set."
        ),
    )
    typeSize: int | None = pyd.Field(
        None,
        ge=1,
        exclude=True,
        description=(
            "Size in bytes of a fixed-size binary type. A Tiozin convention, written as "
            "the `typeSize` custom property, and left out when not set."
        ),
    )
    timeUnit: TiozinTimeUnit | None = pyd.Field(
        None,
        exclude=True,
        description=(
            "Unit of a timestamp or a time. A Tiozin convention, written as the "
            "`timeUnit` custom property, and left out when not set."
        ),
    )

    def effective_type(self) -> LogicalType | None:
        """
        The logical type, taken from the structure when it is not set.

        Examples:

            ```python
            SchemaProperty(name="age", logicalType="integer").effective_type()
            # 'integer'

            SchemaProperty(name="tags", items=SchemaProperty(logicalType="string")).effective_type()
            # 'array'

            SchemaProperty(name="address", properties=[]).effective_type()
            # 'object'

            SchemaProperty(name="unknown").effective_type()
            # None
            ```
        """
        match self:
            case SchemaProperty(logicalType=str() as logical_type):
                return LogicalType(logical_type)
            case SchemaProperty(items=SchemaProperty()):
                return LogicalType.ARRAY
            case SchemaProperty(map=Map()):
                return LogicalType.MAP
            case SchemaProperty(properties=list()):
                return LogicalType.OBJECT
            case _:
                return None

    def is_composite(self) -> bool:
        """
        Whether this property is an object, or an array or map of objects.
        Only composite properties hold nested properties.

        Examples:

            ```python
            schema = Schema(name="users").array("tags", of="string").array("friends", of="object")

            schema["tags"].is_composite()
            # False

            schema["friends"].is_composite()
            # True
            ```
        """
        match self:
            case SchemaProperty(items=SchemaProperty() as items):
                return items.is_composite()
            case SchemaProperty(map=Map(value=SchemaProperty() as value)):
                return value.is_composite()
            case _:
                return self.effective_type() == LogicalType.OBJECT

    def children(self) -> list[SchemaProperty]:
        """
        The properties nested directly in this one, going through arrays and maps.
        Empty when there are none.

        Examples:

            ```python
            schema = Schema(name="users").array("friends", of="object").string("friends.name")

            [child.name for child in schema["friends"].children()]
            # ['name']
            ```
        """
        match self:
            case SchemaProperty(items=SchemaProperty() as items):
                return items.children()
            case SchemaProperty(map=Map(value=SchemaProperty() as value)):
                return value.children()
            case _:
                return self.properties or []

    def child(self, name: str) -> SchemaProperty | None:
        """
        The child with the given name, or None. Names are case-sensitive.

        The name is a single name, not a path. Use `property["a.b"]` for paths.

        Examples:

            ```python
            address.child("city").name
            # 'city'

            address.child("country")
            # None
            ```
        """
        return next(
            (child for child in self.children() if child.name == name),
            None,
        )

    def add(self, child: SchemaProperty) -> Self:
        """
        Adds a child to this property, going through arrays and maps.

        Raises SchemaError when this property is not composite, or when the
        child has no name or shares its name with a sibling.

        Examples:

            ```python
            address.add(SchemaProperty(name="country", logicalType="string"))

            schema["friends"].add(SchemaProperty(name="age", logicalType="integer"))
            schema["friends.age"].logicalType
            # 'integer'

            address.add(SchemaProperty(name="CITY", logicalType="string"))
            # SchemaError: Duplicate property `CITY`
            ```
        """
        match self:
            case SchemaProperty(items=SchemaProperty() as items):
                items.add(child)
                return self
            case SchemaProperty(map=Map(value=SchemaProperty() as value)):
                value.add(child)
                return self

        SchemaError.raise_if(
            not self.is_composite(),
            f"Property `{self.name}` cannot hold nested properties",
        )

        self.has_unique_names([*self.children(), child])

        if self.properties is None:
            self.properties = []

        self.properties.append(child)
        return self

    def remove(self, name: str) -> Self:
        """
        Removes the child with the given name.

        Raises PropertyNotFoundError when there is no such child.

        Examples:

            ```python
            address.remove("zip_code")

            address.remove("country")
            # PropertyNotFoundError: Property `country` not found.
            ```
        """
        child = self.child(name)

        PropertyNotFoundError.raise_if(
            child is None,
            name,
        )

        self.children().remove(child)
        return self

    def cast(self, logical_type: LogicalType | str) -> Self:
        """
        Changes the logical type of this property. The physical type is
        dropped, because it belonged to the old type.

        Raises SchemaError when the logical type does not exist.

        Examples:

            ```python
            property = SchemaProperty(name="id", logicalType="integer", physicalType="bigint")
            property.cast("string")
            property.logicalType, property.physicalType
            # ('string', None)

            property.cast("text")
            # SchemaError: Invalid value 'text'. Must be one of: array, boolean, ...
            ```
        """
        SchemaError.raise_if_not_in(
            logical_type,
            list(LogicalType),
        )

        self.logicalType = LogicalType(logical_type)
        self.physicalType = None
        self.model_fields_set.discard("physicalType")
        return self

    @classmethod
    def of_string(
        cls,
        *,
        minLength: int = None,
        maxLength: int = None,
        pattern: str = None,
        format: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            minLength=minLength,
            maxLength=maxLength,
            pattern=pattern,
            format=format,
        )

    @classmethod
    def of_integer(
        cls,
        *,
        format: IntegerFormat | str = None,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_number(
        cls,
        *,
        format: NumberFormat | str = None,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.NUMBER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_boolean(
        cls,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.BOOLEAN,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
        )

    @classmethod
    def of_date(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.DATE,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_timestamp(
        cls,
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        if timeUnit is not None:
            attributes["timeUnit"] = timeUnit

        p = cls(
            logicalType=LogicalType.TIMESTAMP,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
        )

    @classmethod
    def of_time(
        cls,
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        if timeUnit is not None:
            attributes["timeUnit"] = timeUnit

        p = cls(
            logicalType=LogicalType.TIME,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_time_millis(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIME,
            timeUnit=TiozinTimeUnit.MILLIS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_time_micros(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIME,
            timeUnit=TiozinTimeUnit.MICROS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_time_nanos(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIME,
            timeUnit=TiozinTimeUnit.NANOS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_timestamp_millis(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIMESTAMP,
            timeUnit=TiozinTimeUnit.MILLIS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
        )

    @classmethod
    def of_timestamp_micros(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIMESTAMP,
            timeUnit=TiozinTimeUnit.MICROS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
        )

    @classmethod
    def of_timestamp_nanos(
        cls,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.TIMESTAMP,
            timeUnit=TiozinTimeUnit.NANOS,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
        )

    @classmethod
    def of_timestamp_ntz(
        cls,
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        if timeUnit is not None:
            attributes["timeUnit"] = timeUnit

        p = cls(
            logicalType=LogicalType.TIMESTAMP,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            timezone=False,
        )

    @classmethod
    def of_int8(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.INT8,
        )

    @classmethod
    def of_int16(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.INT16,
        )

    @classmethod
    def of_int32(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.INT32,
        )

    @classmethod
    def of_int64(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.INT64,
        )

    @classmethod
    def of_int128(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.INT128,
        )

    @classmethod
    def of_uint8(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.UINT8,
        )

    @classmethod
    def of_uint16(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.UINT16,
        )

    @classmethod
    def of_uint32(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.UINT32,
        )

    @classmethod
    def of_uint64(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.UINT64,
        )

    @classmethod
    def of_uint128(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.INTEGER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=IntegerFormat.UINT128,
        )

    @classmethod
    def of_float32(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.NUMBER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=NumberFormat.FLOAT32,
        )

    @classmethod
    def of_float64(
        cls,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.NUMBER,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            format=NumberFormat.FLOAT64,
        )

    @classmethod
    def of_decimal(
        cls,
        precision: int,
        scale: int = None,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.NUMBER,
            precision=precision,
            scale=scale,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
        )

    @classmethod
    def of_uuid(
        cls,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            format=TiozinLogicalType.UUID,
        )

    @classmethod
    def of_varchar(
        cls,
        length: int = None,
        *,
        minLength: int = None,
        pattern: str = None,
        format: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            minLength=minLength,
            pattern=pattern,
            format=format,
            maxLength=length,
        )

    @classmethod
    def of_char(
        cls,
        *,
        pattern: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            pattern=pattern,
            minLength=1,
            maxLength=1,
        )

    @classmethod
    def of_binary(
        cls,
        *,
        minLength: int = None,
        maxLength: int = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            binary=True,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            minLength=minLength,
            maxLength=maxLength,
        )

    @classmethod
    def of_fixed(
        cls,
        size: int,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.STRING,
            binary=True,
            typeSize=size,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
        )

    @classmethod
    def of_vector(
        cls,
        of: VectorElementType | str = None,
        dimensions: int = None,
        *,
        distanceMetric: DistanceMetric | str = None,
        embeddingModel: str = None,
        embeddingModelVersion: str = None,
        normalized: bool = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        vector = cls().to_vector(of, dimensions)

        p = cls(
            logicalType=LogicalType.VECTOR,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            distanceMetric=distanceMetric,
            embeddingModel=embeddingModel,
            embeddingModelVersion=embeddingModelVersion,
            normalized=normalized,
            **vector.logicalTypeOptions.model_dump(exclude_unset=True),
        )

    @classmethod
    def of_object(
        cls,
        *,
        minProperties: int = None,
        maxProperties: int = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.OBJECT,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            minProperties=minProperties,
            maxProperties=maxProperties,
        )

    @classmethod
    def of_array(
        cls,
        of: LogicalType | str,
        *,
        minItems: int = None,
        maxItems: int = None,
        uniqueItems: bool = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        p = cls(
            logicalType=LogicalType.ARRAY,
            items=cls(logicalType=str(of)),
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
            minItems=minItems,
            maxItems=maxItems,
            uniqueItems=uniqueItems,
        )

    @classmethod
    def of_map(
        cls,
        value: LogicalType | str,
        key: LogicalType | str = None,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Self:
        map_definition = Map(
            key=cls(logicalType=str(default(key, LogicalType.STRING))),
            value=cls(logicalType=str(value)),
        )

        p = cls(
            logicalType=LogicalType.MAP,
            map=map_definition,
            **attributes,
        )
        return p.with_options(
            logicalTypeOptions,
        )

    def with_options(
        self,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **options,
    ) -> Self:
        """
        Merges the given logical type options and options into the logical
        type options of this property. The options win over the logical type
        options, and an option given as None counts as not set.

        Examples:

            ```python
            SchemaProperty.of_int32().with_options({"minimum": 0}, maximum=100)
            ```
        """
        current = self.logicalTypeOptions
        current = current.model_dump(exclude_unset=True) if current else {}

        given = logicalTypeOptions
        given = given.model_dump(exclude_unset=True) if isinstance(given, pyd.BaseModel) else given

        options = {name: value for name, value in options.items() if value is not None}

        if not given and not options:
            return self

        self.logicalTypeOptions = {**current, **(given or {}), **options}
        return self

    def to_type(
        self,
        type: TypeName,
        precision: int = None,
        scale: int = None,
        length: int = None,
        size: int = None,
        time_unit: TiozinTimeUnit | str = None,
        of: TypeName = None,
        key: TypeName = None,
        value: TypeName = None,
        dimensions: int = None,
    ) -> Self:
        """
        Sets the logical type of this property, without checking
        compatibility. Documentation and constraints are kept.

        Args:
            type:
                An Open Data Contract Standard logical type, such as "integer",
                or a Tiozin logical type, such as "int32" or "decimal".
            precision:
                Number of digits of a decimal.
            scale:
                Number of digits after the point of a decimal.
            length:
                Maximum length of a varchar.
            size:
                Size in bytes of a fixed type.
            time_unit:
                Unit of a time or a timestamp.
            of:
                Type of the items of an array, or of the elements of a vector.
            key:
                Type of the keys of a map.
            value:
                Type of the values of a map.
            dimensions:
                Number of elements of a vector.

        Raises:
            SchemaError:
                If the logical type does not exist, or an argument is missing or
                has an invalid value, such as a fixed type without size or a
                precision of 0. The property is left unchanged.
            TypeError:
                If an argument does not apply to the logical type, such as a length for an integer.

        Examples:

            ```python
            property.to_type("integer")
            property.to_type("int32")
            property.to_type("decimal", precision=10, scale=2)
            property.to_type("array", of="int32")
            ```
        """
        SchemaError.raise_if_not_in(
            type,
            TYPE_NAMES,
        )

        method = getattr(self, f"to_{type}")
        arguments = {
            "precision": precision,
            "scale": scale,
            "length": length,
            "size": size,
            "time_unit": time_unit,
            "of": of,
            "key": key,
            "value": value,
            "dimensions": dimensions,
        }

        return method(**{name: arg for name, arg in arguments.items() if arg is not None})

    def to_string(self) -> Self:
        """Sets the logical type to a string with no length limit."""
        self._clear_type()
        self.logicalType = LogicalType.STRING
        return self

    def to_varchar(self, length: int = None) -> Self:
        """
        Sets the logical type to a string of at most `length` characters, or
        with no limit when `length` is not given.
        """
        SchemaError.raise_if(
            length is not None and length < 1,
            "A varchar requires a length of at least 1",
        )

        if length is None:
            return self.to_string()

        self._clear_type()
        self.logicalType = LogicalType.STRING
        self.logicalTypeOptions = StringOptions(maxLength=length)
        return self

    def to_char(self) -> Self:
        """Sets the logical type to a string of exactly one character."""
        self._clear_type()
        self.logicalType = LogicalType.STRING
        self.logicalTypeOptions = StringOptions(minLength=1, maxLength=1)
        return self

    def to_uuid(self) -> Self:
        """Sets the logical type to a string in the uuid format."""
        self._clear_type()
        self.logicalType = LogicalType.STRING
        self.logicalTypeOptions = StringOptions(format=TiozinLogicalType.UUID)
        return self

    def to_binary(self) -> Self:
        """Sets the logical type to a string of raw bytes."""
        self._clear_type()
        self.logicalType = LogicalType.STRING
        self.binary = True
        return self

    def to_fixed(self, size: int = None) -> Self:
        """Sets the logical type to a string of exactly `size` raw bytes."""
        SchemaError.raise_if(
            size is None,
            "A fixed type requires a size",
        ).raise_if(
            size < 1,
            "A fixed type requires a size of at least 1",
        )

        self._clear_type()
        self.logicalType = LogicalType.STRING
        self.binary = True
        self.typeSize = size
        return self

    def to_integer(self) -> Self:
        """Sets the logical type to a 32-bit integer."""
        return self.to_int32()

    def to_int8(self) -> Self:
        """Sets the logical type to an 8-bit integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.INT8)
        return self

    def to_int16(self) -> Self:
        """Sets the logical type to a 16-bit integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.INT16)
        return self

    def to_int32(self) -> Self:
        """Sets the logical type to a 32-bit integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.INT32)
        return self

    def to_int64(self) -> Self:
        """Sets the logical type to a 64-bit integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.INT64)
        return self

    def to_int128(self) -> Self:
        """Sets the logical type to a 128-bit integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.INT128)
        return self

    def to_uint8(self) -> Self:
        """Sets the logical type to an 8-bit unsigned integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.UINT8)
        return self

    def to_uint16(self) -> Self:
        """Sets the logical type to a 16-bit unsigned integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.UINT16)
        return self

    def to_uint32(self) -> Self:
        """Sets the logical type to a 32-bit unsigned integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.UINT32)
        return self

    def to_uint64(self) -> Self:
        """Sets the logical type to a 64-bit unsigned integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.UINT64)
        return self

    def to_uint128(self) -> Self:
        """Sets the logical type to a 128-bit unsigned integer."""
        self._clear_type()
        self.logicalType = LogicalType.INTEGER
        self.logicalTypeOptions = IntegerOptions(format=IntegerFormat.UINT128)
        return self

    def to_number(self, precision: int = None, scale: int = None) -> Self:
        """
        Sets the logical type to a 32-bit float, or to a decimal when
        `precision` or `scale` is given.
        """
        if precision is not None or scale is not None:
            return self.to_decimal(precision, scale)

        return self.to_float32()

    def to_float32(self) -> Self:
        """Sets the logical type to a 32-bit float."""
        self._clear_type()
        self.logicalType = LogicalType.NUMBER
        self.logicalTypeOptions = NumberOptions(format=NumberFormat.FLOAT32)
        return self

    def to_float64(self) -> Self:
        """Sets the logical type to a 64-bit float."""
        self._clear_type()
        self.logicalType = LogicalType.NUMBER
        self.logicalTypeOptions = NumberOptions(format=NumberFormat.FLOAT64)
        return self

    def to_decimal(self, precision: int = None, scale: int = None) -> Self:
        """
        Sets the logical type to a decimal of `precision` digits, `scale` of
        them after the point, 10 and 0 by default.
        """
        SchemaError.raise_if(
            precision is not None and precision < 1,
            "A decimal requires a precision of at least 1",
        ).raise_if(
            scale is not None and scale < 0,
            "A decimal requires a scale of at least 0",
        )

        self._clear_type()
        self.logicalType = LogicalType.NUMBER
        self.precision = default(precision, 10)
        self.scale = default(scale, 0)
        return self

    def to_boolean(self) -> Self:
        """Sets the logical type to a boolean."""
        self._clear_type()
        self.logicalType = LogicalType.BOOLEAN
        return self

    def to_date(self) -> Self:
        """Sets the logical type to a date."""
        self._clear_type()
        self.logicalType = LogicalType.DATE
        return self

    def to_time(self, time_unit: TiozinTimeUnit | str = None) -> Self:
        """Sets the logical type to a time of day, in micros by default."""
        SchemaError.raise_if_not_in(
            time_unit,
            list(TiozinTimeUnit),
            allow_none=True,
        )

        self._clear_type()
        self.logicalType = LogicalType.TIME
        self.timeUnit = default(time_unit, config.default_schema_time_unit)
        return self

    def to_time_millis(self) -> Self:
        """Sets the logical type to a time of day in millis."""
        return self.to_time(TiozinTimeUnit.MILLIS)

    def to_time_micros(self) -> Self:
        """Sets the logical type to a time of day in micros."""
        return self.to_time(TiozinTimeUnit.MICROS)

    def to_time_nanos(self) -> Self:
        """Sets the logical type to a time of day in nanos."""
        return self.to_time(TiozinTimeUnit.NANOS)

    def to_timestamp(self, time_unit: TiozinTimeUnit | str = None) -> Self:
        """Sets the logical type to a timestamp with timezone, in micros by default."""
        SchemaError.raise_if_not_in(
            time_unit,
            list(TiozinTimeUnit),
            allow_none=True,
        )

        self._clear_type()
        self.logicalType = LogicalType.TIMESTAMP
        self.logicalTypeOptions = TimestampOptions(timezone=True)
        self.timeUnit = default(time_unit, config.default_schema_time_unit)
        return self

    def to_timestamp_millis(self) -> Self:
        """Sets the logical type to a timestamp with timezone in millis."""
        return self.to_timestamp(TiozinTimeUnit.MILLIS)

    def to_timestamp_micros(self) -> Self:
        """Sets the logical type to a timestamp with timezone in micros."""
        return self.to_timestamp(TiozinTimeUnit.MICROS)

    def to_timestamp_nanos(self) -> Self:
        """Sets the logical type to a timestamp with timezone in nanos."""
        return self.to_timestamp(TiozinTimeUnit.NANOS)

    def to_timestamp_ntz(self, time_unit: TiozinTimeUnit | str = None) -> Self:
        """Sets the logical type to a timestamp without timezone, in micros by default."""
        SchemaError.raise_if_not_in(
            time_unit,
            list(TiozinTimeUnit),
            allow_none=True,
        )

        self._clear_type()
        self.logicalType = LogicalType.TIMESTAMP
        self.logicalTypeOptions = TimestampOptions(timezone=False)
        self.timeUnit = default(time_unit, config.default_schema_time_unit)
        return self

    def to_object(self) -> Self:
        """Sets the logical type to an object with no nested properties."""
        self._clear_type()
        self.logicalType = LogicalType.OBJECT
        self.properties = []
        return self

    def to_array(self, of: TypeName = None) -> Self:
        """Sets the logical type to an array of `of` items, strings by default."""
        SchemaError.raise_if_not_in(
            of,
            TYPE_NAMES,
            allow_none=True,
        )

        self._clear_type()
        self.logicalType = LogicalType.ARRAY
        self.items = SchemaProperty().to_type(default(of, LogicalType.STRING))
        return self

    def to_map(
        self,
        key: TypeName = None,
        value: TypeName = None,
    ) -> Self:
        """Sets the logical type to a map from `key` to `value`, strings by default."""
        SchemaError.raise_if_not_in(
            key,
            TYPE_NAMES,
            allow_none=True,
        ).raise_if_not_in(
            value,
            TYPE_NAMES,
            allow_none=True,
        )

        self._clear_type()
        self.logicalType = LogicalType.MAP
        self.map = Map(
            key=SchemaProperty().to_type(default(key, LogicalType.STRING)),
            value=SchemaProperty().to_type(default(value, LogicalType.STRING)),
        )
        return self

    def to_vector(
        self,
        of: VectorElementType | str = None,
        dimensions: int = None,
    ) -> Self:
        """
        Sets the logical type to a vector of `dimensions` elements of the `of`
        type, float32 by default. The dimensions are required.
        """
        SchemaError.raise_if_not_in(
            of,
            list(VectorElementType),
            allow_none=True,
        ).raise_if(
            dimensions is None,
            "A vector requires dimensions",
        ).raise_if(
            dimensions < 1,
            "A vector requires dimensions of at least 1",
        )

        self._clear_type()
        self.logicalType = LogicalType.VECTOR

        self.logicalTypeOptions = VectorOptions(
            elementType=default(of, VectorElementType.FLOAT32),
            dimensions=dimensions,
        )

        return self

    def _clear_type(self) -> None:
        self.logicalType = None

        for field in TypeField:
            setattr(self, field, None)
            self.model_fields_set.discard(field)

        self.customProperties = [
            custom_property
            for custom_property in self.customProperties or []
            if custom_property.vendor is None and custom_property.property != "default"
        ] or None

        if self.customProperties is None:
            self.model_fields_set.discard("customProperties")

    def require(self) -> Self:
        """
        Marks this property as required.

        Examples:

            ```python
            schema["email"].require().required
            # True
            ```
        """
        self.required = True
        return self

    def optional(self) -> Self:
        """
        Marks this property as optional.

        Raises SchemaError when this property is part of the primary key.

        Examples:

            ```python
            schema["email"].optional().required
            # False

            schema["id"].optional()
            # SchemaError: Primary key `id` cannot be optional
            ```
        """
        SchemaError.raise_if(
            self.primaryKey,
            f"Primary key `{self.name}` cannot be optional",
        )

        self.required = False
        return self

    def copy_without_constraints(self) -> SchemaProperty:
        """
        A copy of this property without constraints, at every level: not
        required, not part of the primary key, not unique and not a partition
        column. This property is unchanged.

        Examples:

            ```python
            property = SchemaProperty(
                name="id", logicalType="integer", required=True, primaryKey=True
            )

            property.copy_without_constraints()
            # SchemaProperty(name="id", logicalType="integer", required=False)
            ```
        """
        attributes = self.model_dump(exclude_unset=True, exclude=CONSTRAINT_ATTRIBUTES)
        optional_property = type(self).model_validate(attributes).optional()

        children = optional_property.children()
        children[:] = [child.copy_without_constraints() for child in children]

        return optional_property

    def normalize_field_names(self, case: Case) -> Self:
        """
        Renames every nested property to the given case. This property
        keeps its own name.

        Raises SchemaError when two siblings end up with the same name.

        Examples:

            ```python
            property = SchemaProperty(
                name="Home Address",
                properties=[SchemaProperty(name="Zip Code", logicalType="string")],
            )
            property.normalize_field_names(Case.SNAKE)
            [child.name for child in property.children()]
            # ['zip_code']

            SchemaProperty(
                name="user",
                properties=[SchemaProperty(name="a b"), SchemaProperty(name="a_b")],
            ).normalize_field_names(Case.SNAKE)
            # SchemaError: Duplicate property `a_b`
            ```
        """
        for child in self.children():
            child.rename(case.convert(child.name))
            child.normalize_field_names(case)

        self.has_unique_names(self.children())
        return self

    def sort(self) -> Self:
        """
        Sorts the nested properties by name, ignoring case, at every level.

        Examples:

            ```python
            property = SchemaProperty(
                name="user",
                properties=[
                    SchemaProperty(name="name"),
                    SchemaProperty(name="Age"),
                    SchemaProperty(name="id"),
                ],
            )
            [child.name for child in property.sort().children()]
            # ['Age', 'id', 'name']
            ```
        """
        children = self.children()
        children.sort(key=lambda child: child.name.casefold())

        for child in children:
            child.sort()

        return self

    def flatten(self) -> SchemaProperties:
        """
        Every nested property by its full path, such as "friends.name".
        Parents come before their children.

        Deprecated, and removed in the next major version. Use `find_all_fields()`.

        Examples:

            ```python
            list(address.find_all_fields())
            # ['city', 'zip_code']

            list(schema["friends"].find_all_fields())
            # ['name']
            ```
        """
        warnings.warn(
            "`flatten` is deprecated and will be removed in the next major version. "
            "Use `find_all_fields()` instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.find_all_fields()

    def find(self, pattern: str = None, case_sensitive: bool = None) -> SchemaProperties:
        """
        The nested properties whose full path matches the glob pattern, in
        schema order. Without a pattern, every nested property. Matching is
        case-sensitive by default.

        Examples:

            ```python
            list(schema.root.find("payload.*_name"))
            # ['payload.first_name', 'payload.last_name']
            ```
        """
        pattern = default(pattern, GLOBSTAR)
        globs = pattern.split(PATH_SEPARATOR)

        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if glob_match(path.split(PATH_SEPARATOR), globs, case_sensitive)
        )

    def find_all_fields(self) -> SchemaProperties:
        """
        Every nested property by its full path, such as "friends.name".
        Parents come before their children.

        Examples:

            ```python
            list(address.find_all_fields())
            # ['city', 'zip_code']
            ```
        """
        fields = SchemaProperties()

        for child in self.children():
            fields[child.name] = child

            for path, descendant in child.find_all_fields().items():
                fields[f"{child.name}{PATH_SEPARATOR}{path}"] = descendant

        return fields

    def find_primary_keys(self) -> SchemaProperties:
        """
        The nested properties in the primary key by their full path, in the
        order of their `primaryKeyPosition`. Properties without a position
        come last, in schema order.

        Examples:

            ```python
            list(schema.root.find_primary_keys())
            # ['tenant_id', 'id']
            ```
        """
        keys = [
            (path, property)
            for path, property in self.find_all_fields().items()
            if property.primaryKey
        ]
        keys.sort(
            key=lambda key: (
                key[1].primaryKeyPosition == NO_POSITION,
                key[1].primaryKeyPosition,
            )
        )
        return SchemaProperties(keys)

    def find_partition_columns(self) -> SchemaProperties:
        """
        The nested properties the data is partitioned by, by their full path,
        in the order of their `partitionKeyPosition`. Properties without a
        position come last, in schema order.

        Examples:

            ```python
            list(schema.root.find_partition_columns())
            # ['year', 'month']
            ```
        """
        columns = [
            (path, property)
            for path, property in self.find_all_fields().items()
            if property.partitioned
        ]
        columns.sort(
            key=lambda column: (
                column[1].partitionKeyPosition == NO_POSITION,
                column[1].partitionKeyPosition,
            )
        )
        return SchemaProperties(columns)

    def find_fields_classified_as(self, classification: str) -> SchemaProperties:
        """
        The nested properties with the given `classification`, such as "pii",
        by their full path, in schema order.

        Examples:

            ```python
            list(schema.root.find_fields_classified_as("pii"))
            # ['email', 'profile.phone']
            ```
        """
        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if property.classification == classification
        )

    def find_required_fields(self) -> SchemaProperties:
        """
        The nested properties marked as required, by their full path, in
        schema order.

        Examples:

            ```python
            list(schema.root.find_required_fields())
            # ['id', 'email']
            ```
        """
        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if property.required
        )

    def find_undocumented_fields(self) -> SchemaProperties:
        """
        The nested properties without a description, by their full path, in
        schema order. A blank description counts as no description.

        Examples:

            ```python
            list(schema.root.find_undocumented_fields())
            # ['bio', 'profile.phone']
            ```
        """
        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if not (property.description or "").strip()
        )

    def find_sensitive_candidates(self, terms: str | list[str] = None) -> SchemaProperties:
        """
        The nested properties whose name suggests sensitive data, such as a
        password, a card number, a bank account or a health condition,
        by their full path, in schema order.

        Only properties that hold a value and have no classification yet are
        candidates. Names are compared by whole words, in any case and with
        any separator. Extra `terms` are searched along with the built-in
        ones.

        Examples:

            ```python
            list(schema.root.find_sensitive_candidates())
            # ['card_number', 'account.Password']

            list(schema.root.find_sensitive_candidates(terms="matricula"))
            # ['card_number', 'account.Password', 'nr_matricula']
            ```
        """
        terms = SENSITIVE_TERMS | {Case.FLAT.convert(term) for term in as_list(terms, [])}

        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if not property.is_composite()
            and property.classification is None
            and has_term(property.name, terms, SENSITIVE_WHOLE_NAMES)
        )

    def find_pii_candidates(self, terms: str | list[str] = None) -> SchemaProperties:
        """
        The nested properties whose name suggests personal data, such as a
        name, an email, an address or an identity document, by their full path,
        in schema order. The ones `find_sensitive_candidates` returns are left
        out.

        Only properties that hold a value and have no classification yet are
        candidates. Names are compared by whole words, in any case and with
        any separator. Extra `terms` are searched along with the built-in
        ones.

        Examples:

            ```python
            list(schema.root.find_pii_candidates())
            # ['customerEmail', 'address.zip_code']

            list(schema.root.find_pii_candidates(terms="apelido_interno"))
            # ['customerEmail', 'address.zip_code', 'apelido_interno']
            ```
        """
        terms = PII_TERMS | {Case.FLAT.convert(term) for term in as_list(terms, [])}

        return SchemaProperties(
            (path, property)
            for path, property in self.find_all_fields().items()
            if not property.is_composite()
            and property.classification is None
            and has_term(property.name, terms, PII_WHOLE_NAMES)
            and not has_term(property.name, SENSITIVE_TERMS, SENSITIVE_WHOLE_NAMES)
        )

    def auto_classify(self) -> Self:
        """
        Classifies the nested properties by their names: "sensitive" for the
        ones `find_sensitive_candidates` returns and "pii" for the ones
        `find_pii_candidates` returns. A property that already has a
        classification keeps it.

        Examples:

            ```python
            schema.root.auto_classify()

            list(schema.root.find_fields_classified_as("sensitive"))
            # ['card_number']

            list(schema.root.find_fields_classified_as("pii"))
            # ['customerEmail']
            ```
        """
        self.find_sensitive_candidates().classify(TiozinClassification.SENSITIVE)
        self.find_pii_candidates().classify(TiozinClassification.PII)
        return self

    @pyd.field_validator("properties")
    @classmethod
    def has_unique_names(
        cls, properties: list[SchemaProperty] | None
    ) -> list[SchemaProperty] | None:
        """
        Raises SchemaError when a property has no name or shares its name
        with a sibling. Names are case-sensitive, so "id" and "ID" are
        different properties.

        Examples:

            ```python
            SchemaProperty(
                name="user",
                properties=[SchemaProperty(name="id"), SchemaProperty(name="id")],
            )
            # SchemaError: Duplicate property `id`
            ```
        """
        seen_names = set()

        for property in properties or []:
            SchemaError.raise_if(
                not property.name,
                "Every nested property must have a name",
            ).raise_if(
                property.name in seen_names,
                f"Duplicate property `{property.name}`",
            )
            seen_names.add(property.name)

        return properties

    @pyd.field_validator("logicalTypeOptions", mode="before")
    @classmethod
    def has_options_of_its_logical_type(cls, options: Any, info: pyd.ValidationInfo) -> Any:
        """
        Reads the options as the options of the logical type of the property.

        Examples:

            ```python
            property = SchemaProperty(
                name="age",
                logicalType="integer",
                logicalTypeOptions={"minimum": 0},
            )
            property.logicalTypeOptions
            # IntegerOptions(format='i32', multipleOf=None, minimum=0, ...)
            ```
        """
        if not isinstance(options, dict):
            return options

        options_type = OPTIONS_BY_LOGICAL_TYPE.get(
            info.data.get("logicalType"),
            LogicalTypeOptions,
        )
        return options_type.model_validate(options)

    @pyd.field_validator("relationships")
    @classmethod
    def has_relationships_without_source(
        cls, relationships: list[Relationship] | None
    ) -> list[Relationship] | None:
        """
        Raises SchemaError when a relationship names its source, which is
        always the property itself.

        Examples:

            ```python
            SchemaProperty(name="customer_id", relationships=[Relationship(to="customers.id")])

            SchemaProperty(
                name="customer_id",
                relationships=[
                    Relationship(**{"from": "orders.customer_id", "to": "customers.id"}),
                ],
            )
            # SchemaError: A property relationship cannot have `from`: ...
            ```
        """
        for relationship in relationships or []:
            SchemaError.raise_if(
                relationship.from_ is not None,
                "A property relationship cannot have `from`: the source is the property itself",
            )

        return relationships

    @pyd.model_validator(mode="after")
    def has_items_definition(self) -> Self:
        """
        Defaults the items of an array property to string when they are not given.

        Examples:

            ```python
            SchemaProperty(name="tags", logicalType="array").items.logicalType
            # 'string'
            ```
        """
        if self.logicalType == LogicalType.ARRAY and self.items is None:
            self.items = SchemaProperty(logicalType=LogicalType.STRING)
        return self

    @pyd.model_validator(mode="after")
    def has_map_definition(self) -> Self:
        """
        Defaults the key and the value of a map property to string when its map is not given.

        Examples:

            ```python
            SchemaProperty(name="scores", logicalType="map").map.value.logicalType
            # 'string'
            ```
        """
        if self.logicalType == LogicalType.MAP and self.map is None:
            self.map = Map()
        return self

    def __getitem__(self, path: str | Iterable[str]) -> SchemaProperty:
        path = PropertyPath(path)
        current = self

        for name in path:
            current = current.child(name)
            PropertyNotFoundError.raise_if(
                current is None,
                str(path),
            )

        return current

    def __contains__(self, path: str | Iterable[str]) -> bool:
        try:
            self[path]
        except PropertyNotFoundError:
            return False
        return True


Property: TypeAlias = SchemaProperty

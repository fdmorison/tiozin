"""
The schema domain model.

The models follow the schema section of the Open Data Contract Standard
v3.2.0: same attributes, same names and same defaults. `Schema` is also a
Tiozin `Metadata`, so it reads and writes files.

Examples:

    ```python
    from tiozin import Schema, SchemaProperty

    schema = Schema(
        name="users",
        properties=[
            SchemaProperty(name="id", logicalType="integer", primaryKey=True),
            SchemaProperty(name="email", logicalType="string", classification="pii"),
        ],
    )
    ```
"""

from .authoritative_definition import AuthoritativeDefinition
from .constraint import Constraint
from .context import Context
from .custom_property import CustomProperty
from .element import Element
from .enum_value import EnumValue
from .enums import (
    Case,
    DistanceMetric,
    IntegerFormat,
    LogicalType,
    NumberFormat,
    QualityDimension,
    QualityMetric,
    QualityType,
    RelationshipType,
    SemanticType,
    TiozinClassification,
    TiozinCustomProperty,
    TiozinLogicalType,
    TiozinTimeUnit,
    TypeField,
    VectorElementType,
)
from .map import Map
from .model import Model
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
from .path import PropertyPath
from .properties import SchemaProperties
from .property import Property, SchemaProperty
from .quality import Quality
from .relationship import Relationship
from .schema import Schema
from .synonym import Synonym
from .verified_statement import VerifiedStatement

Map.model_rebuild(_types_namespace={"SchemaProperty": SchemaProperty})
SchemaProperty.model_rebuild()
Schema.model_rebuild()

__all__ = [
    "ArrayOptions",
    "AuthoritativeDefinition",
    "Case",
    "Constraint",
    "TiozinClassification",
    "TiozinCustomProperty",
    "Context",
    "CustomProperty",
    "DateOptions",
    "DistanceMetric",
    "Element",
    "EnumValue",
    "IntegerFormat",
    "IntegerOptions",
    "LogicalType",
    "LogicalTypeOptions",
    "Map",
    "Model",
    "NumberFormat",
    "NumberOptions",
    "ObjectOptions",
    "Property",
    "SchemaProperties",
    "SchemaProperty",
    "PropertyPath",
    "Quality",
    "QualityDimension",
    "QualityMetric",
    "QualityType",
    "Relationship",
    "RelationshipType",
    "Schema",
    "SemanticType",
    "StringOptions",
    "Synonym",
    "TiozinLogicalType",
    "TiozinTimeUnit",
    "TimestampOptions",
    "TypeField",
    "VectorElementType",
    "VectorOptions",
    "VerifiedStatement",
]

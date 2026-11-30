from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypedDict

if TYPE_CHECKING:
    from .model import (
        AuthoritativeDefinition,
        CustomProperty,
        EnumValue,
        LogicalTypeOptions,
        Quality,
        Relationship,
        SchemaProperty,
        SemanticType,
        Synonym,
        TiozinTimeUnit,
    )
    from .model.stable_id import StableId


class BasePropertyKwargs(TypedDict, total=False):
    """
    Attributes common to every property a Schema builder adds.
    """

    # ODCS
    id: StableId
    physicalType: str
    physicalName: str
    description: str
    businessName: str
    deprecated: bool
    synonyms: list[Synonym]
    authoritativeDefinitions: list[AuthoritativeDefinition]
    tags: list[str]
    customProperties: list[CustomProperty]
    relationships: list[Relationship]
    quality: list[Quality]
    required: bool
    unique: bool
    primaryKey: bool
    primaryKeyPosition: int
    partitioned: bool
    partitionKeyPosition: int
    semanticType: SemanticType | str
    classification: str
    criticalDataElement: bool
    encryptedName: str
    transformSourceObjects: list[str]
    transformLogic: str
    transformDescription: str
    examples: list[Any]
    enum: list[EnumValue]

    # Tiozin Custom Properties
    typeName: str
    namespace: str


class PropertyKwargs(BasePropertyKwargs, total=False):
    """
    Every attribute of a property: the common ones and those that belong to a
    specific type.
    """

    # ODCS
    properties: list[SchemaProperty]
    logicalTypeOptions: LogicalTypeOptions | dict[str, Any]

    # Tiozin Custom Properties
    binary: bool
    precision: int
    scale: int
    typeSize: int
    timeUnit: TiozinTimeUnit | str

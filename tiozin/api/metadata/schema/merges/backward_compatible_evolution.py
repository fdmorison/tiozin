from __future__ import annotations

from typing import TYPE_CHECKING

from tiozin.utils import default

from .schema_merge_strategy import SchemaMergeStrategy

if TYPE_CHECKING:
    from ..model import Schema, SchemaProperty

CONSTRAINT_ATTRIBUTES = {
    "primaryKey",
    "primaryKeyPosition",
    "unique",
    "partitioned",
    "partitionKeyPosition",
}


class BackwardCompatibleEvolution(SchemaMergeStrategy):
    """
    Evolves a contract schema with an observed schema, such as one inferred
    from the data, keeping backward compatibility: consumers of the contract
    still find every property they knew, and data without the new properties
    stays valid.

    The contract is the target and the observed schema is the source.
    Properties are matched by name, and names are compared case-sensitively.

    - A property in both schemas keeps its contract definition. If both have
      the same type, their nested properties evolve by these same rules.
    - A property only in the observed schema is added to the contract as
      optional, without key, uniqueness or partitioning constraints.
    - A property only in the contract is kept. Data that no longer carries
      it has null values in it.

    With numeric promotion on, a number in both schemas also takes a larger
    observed type:

    - An integer takes the observed format when it is larger and has the same
      sign, such as i32 to i64.
    - A floating point number takes the observed format when it is larger,
      such as f32 to f64.
    - A decimal takes the observed precision when it is larger and the scale
      is the same, such as decimal(10,2) to decimal(12,2).

    Attributes:
        allow_numeric_promotion: Whether an integer, floating point number or decimal
            in both schemas takes a larger observed type. Defaults to False.

    Examples:

        ```python
        contract = (
            Schema(name="users")
            .integer("id", required=True, primaryKey=True)
        )
        observed = (
            Schema(name="users")
            .integer("id")
            .string("email", unique=True)
        )

        BackwardCompatibleEvolution().merge(contract, observed)
        # Same as contract.evolve(observed)

        contract.model_dump(exclude_unset=True)
        # {
        #     "name": "users",
        #     "properties": [
        #         {"name": "id", "logicalType": "integer", "required": True, "primaryKey": True},
        #         {"name": "email", "logicalType": "string", "required": False},
        #     ],
        # }
        ```
    """

    def __init__(self, allow_numeric_promotion: bool = None) -> None:
        self.allow_numeric_promotion = default(allow_numeric_promotion, False)

    def merge(self, target: Schema, source: Schema) -> Schema:
        self.evolve(target.root, source.root)
        return target

    def evolve(self, contract: SchemaProperty, observed: SchemaProperty) -> SchemaProperty:
        """
        Evolves the contract property with the observed property, when both have
        the same structure. Otherwise the contract is returned unchanged.

        Examples:

            ```python
            contract = SchemaProperty(
                name="profile",
                logicalType="object",
                properties=[]
            )
            observed = SchemaProperty(
                name="profile",
                logicalType="object",
                properties=[{"name": "age", "logicalType": "integer"}],
            )

            BackwardCompatibleEvolution().evolve(contract, observed)
            # contract now has an optional "age" property
            ```
        """
        from ..model import IntegerOptions, LogicalType, NumberOptions

        contract_type = contract.effective_type()
        observed_type = observed.effective_type()

        if contract_type != observed_type:
            return contract

        match contract_type:
            case LogicalType.ARRAY:
                self.evolve(contract.items, observed.items)
            case LogicalType.MAP:
                self.evolve(contract.map.value, observed.map.value)
            case LogicalType.OBJECT:
                for observed_child in observed.children():
                    contract_child = contract.child(observed_child.name)

                    if contract_child is None:
                        contract.add(self.as_optional_property(observed_child))
                        continue

                    self.evolve(contract_child, observed_child)
            case LogicalType.INTEGER if self.allow_numeric_promotion:
                contract_options = default(contract.logicalTypeOptions, IntegerOptions())
                observed_options = default(observed.logicalTypeOptions, IntegerOptions())
                if contract_options.format < observed_options.format:
                    contract.with_options(format=observed_options.format)
            case LogicalType.NUMBER if self.allow_numeric_promotion:
                contract_options = default(contract.logicalTypeOptions, NumberOptions())
                observed_options = default(observed.logicalTypeOptions, NumberOptions())
                if contract_options.format < observed_options.format:
                    contract.with_options(format=observed_options.format)
                if (
                    contract.precision is not None
                    and observed.precision is not None
                    and contract.scale == observed.scale
                    and contract.precision < observed.precision
                ):
                    contract.precision = observed.precision

        return contract

    def as_optional_property(self, property: SchemaProperty) -> SchemaProperty:
        """
        A copy of the property as it enters the contract schema: optional and
        without constraints, at every level.

        Examples:

            ```python
            property = SchemaProperty(
                name="id", logicalType="integer", required=True, primaryKey=True
            )

            BackwardCompatibleEvolution().as_optional_property(property)
            # SchemaProperty(name="id", logicalType="integer", required=False)
            ```
        """
        attributes = property.model_dump(exclude_unset=True, exclude=CONSTRAINT_ATTRIBUTES)
        optional_property = type(property).model_validate(attributes).optional()

        # children() returns the live list, through arrays and maps
        children = optional_property.children()
        children[:] = [self.as_optional_property(child) for child in children]

        return optional_property

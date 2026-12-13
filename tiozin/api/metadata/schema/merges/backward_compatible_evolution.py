from __future__ import annotations

from typing import TYPE_CHECKING

from tiozin.utils import default

from .schema_merge_strategy import SchemaMergeStrategy

if TYPE_CHECKING:
    from ..model import Schema, SchemaProperty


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
    - A property only in the observed schema is added to the contract
      without constraints, at every level: not required, not part of the
      primary key, not unique and not a partition column.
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
        keep_observed_order: Whether the properties follow the order of the observed
            schema, at every level. Properties only in the contract come last, in their
            contract order. Defaults to False.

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

    def __init__(
        self,
        allow_numeric_promotion: bool = None,
        keep_observed_order: bool = None,
    ) -> None:
        self.allow_numeric_promotion = default(allow_numeric_promotion, False)
        self.keep_observed_order = default(keep_observed_order, False)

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
                        contract.add(observed_child.copy_without_constraints())
                        continue

                    self.evolve(contract_child, observed_child)

                if self.keep_observed_order:
                    order = {child.name: index for index, child in enumerate(observed.children())}
                    contract.children().sort(key=lambda child: order.get(child.name, len(order)))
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

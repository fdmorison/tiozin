import pytest

from tiozin import Schema, SchemaProperty
from tiozin.api.metadata.schema.merges import BackwardCompatibleEvolution


def test_merge_should_add_new_property():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "email"]
    assert actual == expected


def test_merge_should_add_new_property_as_optional():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("email", required=True)

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    assert result["email"].required is False


def test_merge_should_add_new_property_without_constraints():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string(
        "email",
        primaryKey=True,
        primaryKeyPosition=1,
        unique=True,
        partitioned=True,
        partitionKeyPosition=1,
    )

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = (
        result["email"].primaryKey,
        result["email"].primaryKeyPosition,
        result["email"].unique,
        result["email"].partitioned,
        result["email"].partitionKeyPosition,
    )
    expected = (
        None,
        -1,
        False,
        False,
        -1,
    )
    assert actual == expected


def test_merge_should_preserve_attributes_of_new_property():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string(
        "email",
        description="Contact email",
        physicalType="varchar(100)",
        tags=["pii"],
    )

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = (
        result["email"].description,
        result["email"].physicalType,
        result["email"].tags,
    )
    expected = (
        "Contact email",
        "varchar(100)",
        ["pii"],
    )
    assert actual == expected


def test_merge_should_preserve_existing_property():
    # Arrange
    contract = Schema(name="contract").string("id", required=True, primaryKey=True)
    observed = Schema(name="observed").string("id", required=False, unique=True)

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = (
        result["id"].required,
        result["id"].primaryKey,
        result["id"].unique,
    )
    expected = (
        True,
        True,
        False,
    )
    assert actual == expected


def test_merge_should_never_remove_target_property():
    # Arrange
    contract = Schema(name="contract").string("id").string("phone", required=True)
    observed = Schema(name="observed").string("id")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "string"},
            {"name": "phone", "logicalType": "string", "required": True},
        ],
    }
    assert actual == expected


def test_merge_should_add_everything_when_target_is_empty():
    # Arrange
    contract = Schema(name="contract")
    observed = Schema(name="observed").string("id").object("address").string("address.city")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "address", "address.city"]
    assert actual == expected


def test_merge_should_preserve_target_when_source_is_empty():
    # Arrange
    contract = Schema(name="contract").string("id", required=True)
    observed = Schema(name="observed")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "string", "required": True},
        ],
    }
    assert actual == expected


def test_merge_should_return_evolved_target():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("email")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    assert result is contract


def test_merge_should_not_change_source():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("email", required=True, primaryKey=True)

    # Act
    BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = observed.model_dump(exclude_unset=True)
    expected = {
        "name": "observed",
        "properties": [
            {
                "name": "email",
                "logicalType": "string",
                "required": True,
                "primaryKey": True,
            },
        ],
    }
    assert actual == expected


def test_merge_should_add_copy_of_source_property():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("email")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)
    result["email"].description = "Changed after merge"

    # Assert
    assert observed["email"].description is None


def test_merge_should_add_new_property_inside_object():
    # Arrange
    contract = Schema(name="contract").object("address").string("address.city")
    observed = Schema(name="observed").object("address").string("address.zip")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["address", "address.city", "address.zip"]
    assert actual == expected


def test_merge_should_add_new_property_inside_array_of_objects():
    # Arrange
    contract = Schema(name="contract").array("friends", of="object").string("friends.name")
    observed = Schema(name="observed").array("friends", of="object").integer("friends.age")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["friends", "friends.name", "friends.age"]
    assert actual == expected


def test_merge_should_add_new_property_inside_map_of_objects():
    # Arrange
    contract = Schema(name="contract").map("scores", value="object").integer("scores.points")
    observed = Schema(name="observed").map("scores", value="object").string("scores.label")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["scores", "scores.points", "scores.label"]
    assert actual == expected


def test_merge_should_relax_descendants_of_new_object():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = (
        Schema(name="observed")
        .object("address", required=True)
        .string(
            "address.zip",
            required=True,
            primaryKey=True,
            unique=True,
            partitioned=True,
        )
    )

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = (
        result["address.zip"].required,
        result["address.zip"].primaryKey,
        result["address.zip"].unique,
        result["address.zip"].partitioned,
    )
    expected = (
        False,
        None,
        False,
        False,
    )
    assert actual == expected


@pytest.mark.parametrize(
    "contract, observed, expected",
    [
        (
            Schema(name="contract").string("id"),
            Schema(name="observed").integer("id"),
            {
                "name": "contract",
                "properties": [
                    {"name": "id", "logicalType": "string"},
                ],
            },
        ),
        (
            Schema(name="contract").object("x").string("x.a"),
            Schema(name="observed").array("x", of="object").string("x.b"),
            {
                "name": "contract",
                "properties": [
                    {
                        "name": "x",
                        "logicalType": "object",
                        "properties": [{"name": "a", "logicalType": "string"}],
                    },
                ],
            },
        ),
        (
            Schema(name="contract").array("m", of="object").string("m.a"),
            Schema(
                name="observed",
                properties=[
                    SchemaProperty(
                        name="m",
                        logicalType="array",
                        items=SchemaProperty(
                            logicalType="array",
                            items=SchemaProperty(
                                logicalType="object",
                                properties=[SchemaProperty(name="b", logicalType="string")],
                            ),
                        ),
                    ),
                ],
            ),
            {
                "name": "contract",
                "properties": [
                    {
                        "name": "m",
                        "logicalType": "array",
                        "items": {
                            "logicalType": "object",
                            "properties": [{"name": "a", "logicalType": "string"}],
                        },
                    },
                ],
            },
        ),
    ],
    ids=[
        "scalar_type_differs",
        "object_vs_array_of_objects",
        "array_nesting_differs",
    ],
)
def test_merge_should_preserve_target_type(contract: Schema, observed: Schema, expected: dict):
    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    assert actual == expected


def test_merge_should_keep_contract_order_by_default():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "email", "name"]
    assert actual == expected


def test_merge_should_keep_contract_order_when_observed_order_is_off():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=False).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "email", "name"]
    assert actual == expected


def test_merge_should_keep_observed_order_when_observed_order_is_on():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["name", "id", "email"]
    assert actual == expected


def test_merge_should_add_new_property_at_observed_position_when_observed_order_is_on():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("phone").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["name", "phone", "id", "email"]
    assert actual == expected


def test_merge_should_keep_contract_only_properties_at_end_when_observed_order_is_on():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("email")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["email", "id", "name"]
    assert actual == expected


def test_merge_should_keep_observed_order_inside_object_when_observed_order_is_on():
    # Arrange
    contract = (
        Schema(name="contract")
        .object("customer")
        .string("customer.id")
        .string("customer.email")
        .string("customer.name")
    )
    observed = (
        Schema(name="observed")
        .object("customer")
        .string("customer.name")
        .string("customer.id")
        .string("customer.email")
    )

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["customer", "customer.name", "customer.id", "customer.email"]
    assert actual == expected


def test_merge_should_keep_observed_order_inside_array_of_objects_when_observed_order_is_on():
    # Arrange
    contract = (
        Schema(name="contract")
        .array("customers", of="object")
        .string("customers.id")
        .string("customers.email")
        .string("customers.name")
    )
    observed = (
        Schema(name="observed")
        .array("customers", of="object")
        .string("customers.name")
        .string("customers.id")
        .string("customers.email")
    )

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["customers", "customers.name", "customers.id", "customers.email"]
    assert actual == expected


def test_merge_should_keep_observed_order_inside_map_of_objects_when_observed_order_is_on():
    # Arrange
    contract = (
        Schema(name="contract")
        .map("customers", value="object")
        .string("customers.id")
        .string("customers.email")
        .string("customers.name")
    )
    observed = (
        Schema(name="observed")
        .map("customers", value="object")
        .string("customers.name")
        .string("customers.id")
        .string("customers.email")
    )

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["customers", "customers.name", "customers.id", "customers.email"]
    assert actual == expected


def test_merge_should_keep_contract_order_for_empty_observed_when_observed_order_is_on():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "email", "name"]
    assert actual == expected


def test_merge_should_keep_observed_order_for_empty_contract_when_observed_order_is_on():
    # Arrange
    contract = Schema(name="contract")
    observed = Schema(name="observed").string("name").string("id").string("email")

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["name", "id", "email"]
    assert actual == expected


def test_merge_should_keep_contract_order_for_different_types_when_observed_order_is_on():
    # Arrange
    contract = (
        Schema(name="contract")
        .object("customers")
        .string("customers.id")
        .string("customers.email")
        .string("customers.name")
    )
    observed = (
        Schema(name="observed")
        .array("customers", of="object")
        .string("customers.name")
        .string("customers.id")
        .string("customers.email")
    )

    # Act
    result = BackwardCompatibleEvolution(keep_observed_order=True).merge(contract, observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["customers", "customers.id", "customers.email", "customers.name"]
    assert actual == expected


def test_merge_should_not_promote_integer_by_default():
    # Arrange
    contract = Schema(name="contract").int32("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_promote_number_by_default():
    # Arrange
    contract = Schema(name="contract").float32("price")
    observed = Schema(name="observed").float64("price")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f32"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_promote_decimal_by_default():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10, 2)
    observed = Schema(name="observed").decimal("price", 12, 2)

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 10},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_not_promote_integer_when_numeric_promotion_is_off():
    # Arrange
    contract = Schema(name="contract").int32("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=False).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        ],
    }
    assert actual == expected


def test_merge_should_promote_integer_to_larger_format():
    # Arrange
    contract = Schema(name="contract").int32("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
        ],
    }
    assert actual == expected


def test_merge_should_promote_integer_with_default_format_to_larger_format():
    # Arrange
    contract = Schema(name="contract").integer("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
        ],
    }
    assert actual == expected


def test_merge_should_promote_integer_to_default_format():
    # Arrange
    contract = Schema(name="contract").int8("id")
    observed = Schema(name="observed").integer("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        ],
    }
    assert actual == expected


def test_merge_should_promote_unsigned_integer_to_larger_format():
    # Arrange
    contract = Schema(name="contract").uint8("id")
    observed = Schema(name="observed").uint32("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "u32"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_narrow_integer_format():
    # Arrange
    contract = Schema(name="contract").int64("id")
    observed = Schema(name="observed").int32("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_narrow_integer_with_default_format():
    # Arrange
    contract = Schema(name="contract").integer("id")
    observed = Schema(name="observed").int8("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer"},
        ],
    }
    assert actual == expected


def test_merge_should_keep_integer_with_same_format():
    # Arrange
    contract = Schema(name="contract").integer("id")
    observed = Schema(name="observed").integer("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer"},
        ],
    }
    assert actual == expected


def test_merge_should_not_promote_integer_with_different_sign():
    # Arrange
    contract = Schema(name="contract").int32("id")
    observed = Schema(name="observed").uint64("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        ],
    }
    assert actual == expected


def test_merge_should_keep_contract_options_when_promoting_integer():
    # Arrange
    contract = Schema(name="contract").integer("id", logicalTypeOptions={"minimum": 0})
    observed = Schema(name="observed").int64("id")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "id",
                "logicalType": "integer",
                "logicalTypeOptions": {"format": "i64", "minimum": 0},
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_integer_array_items():
    # Arrange
    contract = Schema(
        name="contract",
        properties=[
            SchemaProperty(
                name="ids",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="integer",
                    logicalTypeOptions={"format": "i32"},
                ),
            ),
        ],
    )
    observed = Schema(
        name="observed",
        properties=[
            SchemaProperty(
                name="ids",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="integer",
                    logicalTypeOptions={"format": "i64"},
                ),
            ),
        ],
    )

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "ids",
                "logicalType": "array",
                "items": {"logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_integer_map_values():
    # Arrange
    contract = Schema(
        name="contract",
        properties=[
            SchemaProperty(
                name="scores",
                logicalType="map",
                map={
                    "key": SchemaProperty(logicalType="string"),
                    "value": SchemaProperty(
                        logicalType="integer",
                        logicalTypeOptions={"format": "i32"},
                    ),
                },
            ),
        ],
    )
    observed = Schema(
        name="observed",
        properties=[
            SchemaProperty(
                name="scores",
                logicalType="map",
                map={
                    "key": SchemaProperty(logicalType="string"),
                    "value": SchemaProperty(
                        logicalType="integer",
                        logicalTypeOptions={"format": "i64"},
                    ),
                },
            ),
        ],
    )

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "scores",
                "logicalType": "map",
                "map": {
                    "key": {"logicalType": "string"},
                    "value": {"logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
                },
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_number_to_larger_format():
    # Arrange
    contract = Schema(name="contract").float32("price")
    observed = Schema(name="observed").float64("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
        ],
    }
    assert actual == expected


def test_merge_should_promote_number_with_default_format_to_larger_format():
    # Arrange
    contract = Schema(name="contract").number("price")
    observed = Schema(name="observed").float64("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_narrow_number_format():
    # Arrange
    contract = Schema(name="contract").float64("price")
    observed = Schema(name="observed").float32("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
        ],
    }
    assert actual == expected


def test_merge_should_not_narrow_number_to_default_format():
    # Arrange
    contract = Schema(name="contract").float64("price")
    observed = Schema(name="observed").number("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
        ],
    }
    assert actual == expected


def test_merge_should_keep_number_with_default_format_equal_to_observed():
    # Arrange
    contract = Schema(name="contract").number("price")
    observed = Schema(name="observed").float32("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number"},
        ],
    }
    assert actual == expected


def test_merge_should_keep_number_with_same_format():
    # Arrange
    contract = Schema(name="contract").number("price")
    observed = Schema(name="observed").number("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number"},
        ],
    }
    assert actual == expected


def test_merge_should_keep_contract_options_when_promoting_number():
    # Arrange
    contract = Schema(name="contract").number("price", logicalTypeOptions={"minimum": 0})
    observed = Schema(name="observed").float64("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "logicalTypeOptions": {"format": "f64", "minimum": 0},
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_number_array_items():
    # Arrange
    contract = Schema(
        name="contract",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="number",
                    logicalTypeOptions={"format": "f32"},
                ),
            ),
        ],
    )
    observed = Schema(
        name="observed",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="number",
                    logicalTypeOptions={"format": "f64"},
                ),
            ),
        ],
    )

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "prices",
                "logicalType": "array",
                "items": {"logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_number_map_values():
    # Arrange
    contract = Schema(
        name="contract",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="map",
                map={
                    "key": SchemaProperty(logicalType="string"),
                    "value": SchemaProperty(
                        logicalType="number",
                        logicalTypeOptions={"format": "f32"},
                    ),
                },
            ),
        ],
    )
    observed = Schema(
        name="observed",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="map",
                map={
                    "key": SchemaProperty(logicalType="string"),
                    "value": SchemaProperty(
                        logicalType="number",
                        logicalTypeOptions={"format": "f64"},
                    ),
                },
            ),
        ],
    )

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "prices",
                "logicalType": "map",
                "map": {
                    "key": {"logicalType": "string"},
                    "value": {"logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
                },
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_decimal_to_larger_precision():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10, 2)
    observed = Schema(name="observed").decimal("price", 12, 2)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 12},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_not_narrow_decimal_precision():
    # Arrange
    contract = Schema(name="contract").decimal("price", 12, 2)
    observed = Schema(name="observed").decimal("price", 10, 2)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 12},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_keep_decimal_with_same_precision():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10, 2)
    observed = Schema(name="observed").decimal("price", 10, 2)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 10},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_not_promote_decimal_with_different_scale():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10, 2)
    observed = Schema(name="observed").decimal("price", 12, 4)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 10},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_decimal_without_scale_to_larger_precision():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10)
    observed = Schema(name="observed").decimal("price", 12)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "customProperties": [
                    {"property": "precision", "value": 12},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_not_turn_float_into_decimal():
    # Arrange
    contract = Schema(name="contract").float32("price")
    observed = Schema(name="observed").decimal("price", 12, 2)

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "price", "logicalType": "number", "logicalTypeOptions": {"format": "f32"}},
        ],
    }
    assert actual == expected


def test_merge_should_keep_decimal_precision_when_observed_is_float():
    # Arrange
    contract = Schema(name="contract").decimal("price", 10, 2)
    observed = Schema(name="observed").float64("price")

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "price",
                "logicalType": "number",
                "logicalTypeOptions": {"format": "f64"},
                "customProperties": [
                    {"property": "precision", "value": 10},
                    {"property": "scale", "value": 2},
                ],
            },
        ],
    }
    assert actual == expected


def test_merge_should_promote_decimal_array_items():
    # Arrange
    contract = Schema(
        name="contract",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="number",
                    precision=10,
                    scale=2,
                ),
            ),
        ],
    )
    observed = Schema(
        name="observed",
        properties=[
            SchemaProperty(
                name="prices",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="number",
                    precision=12,
                    scale=2,
                ),
            ),
        ],
    )

    # Act
    result = BackwardCompatibleEvolution(allow_numeric_promotion=True).merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "prices",
                "logicalType": "array",
                "items": {
                    "logicalType": "number",
                    "customProperties": [
                        {"property": "precision", "value": 12},
                        {"property": "scale", "value": 2},
                    ],
                },
            },
        ],
    }
    assert actual == expected


def test_merge_should_add_property_whose_name_differs_only_by_case():
    # Arrange
    contract = Schema(name="contract").string("id")
    observed = Schema(name="observed").string("ID")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "string"},
            {"name": "ID", "logicalType": "string", "required": False},
        ],
    }
    assert actual == expected


def test_merge_should_add_nested_property_whose_name_differs_only_by_case():
    # Arrange
    contract = Schema(name="contract").object("address").string("address.city")
    observed = Schema(name="observed").object("address").string("address.City")

    # Act
    result = BackwardCompatibleEvolution().merge(contract, observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "properties": [
                    {"name": "city", "logicalType": "string"},
                    {"name": "City", "logicalType": "string", "required": False},
                ],
            },
        ],
    }
    assert actual == expected

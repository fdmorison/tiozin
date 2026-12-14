import json
from pathlib import Path

import jsonschema
import pytest

from tiozin import Schema, SchemaProperty
from tiozin.api.metadata.schema.converters.spark import SparkTimeType
from tiozin.api.metadata.schema.model import Context, StringOptions
from tiozin.exceptions import ModelError, PropertyNotFoundError, SchemaError


def test_add_should_add_property():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.add("name", "string")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [{"name": "name", "logicalType": "string"}],
    }
    assert actual == expected


def test_add_should_return_same_schema():
    # Arrange
    schema = Schema(name="users")

    # Act
    result = schema.add("name", "string")

    # Assert
    assert result is schema


def test_add_should_set_attributes():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.add("email", "string", required=True, description="Email address")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "email",
                "logicalType": "string",
                "required": True,
                "description": "Email address",
            }
        ],
    }
    assert actual == expected


def test_add_should_add_property_inside_object():
    # Arrange
    schema = Schema(name="users").object("profile")

    # Act
    schema.add("profile.age", "integer")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["profile", "profile.age"]
    assert actual == expected


def test_add_should_add_property_whose_name_differs_only_by_case():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act
    schema.add("NAME", "string")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["name", "NAME"]
    assert actual == expected


def test_add_should_raise_schema_error_when_name_exists():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.add("name", "string")


def test_add_should_raise_property_not_found_when_parent_does_not_exist():
    # Arrange
    schema = Schema(name="users")

    # Act / Assert
    with pytest.raises(PropertyNotFoundError):
        schema.add("profile.age", "integer")


def test_add_should_raise_schema_error_when_parent_cannot_hold_properties():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.add("name.first", "string")


def test_add_property_should_add_property_named_after_path():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="integer", required=True)

    # Act
    result = schema.add_property("age", prop)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [{"name": "age", "logicalType": "integer", "required": True}],
    }
    assert actual == expected


def test_add_property_should_add_property_inside_object():
    # Arrange
    schema = Schema(name="users").object("profile")
    prop = SchemaProperty(logicalType="integer")

    # Act
    schema.add_property("profile.age", prop)

    # Assert
    actual = schema["profile"].model_dump(exclude_unset=True)
    expected = {
        "name": "profile",
        "logicalType": "object",
        "properties": [{"name": "age", "logicalType": "integer"}],
    }
    assert actual == expected


def test_add_property_should_create_missing_parent_as_object():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("address.street", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "properties": [{"name": "street", "logicalType": "string"}],
            }
        ],
    }
    assert actual == expected


def test_add_property_should_create_missing_parents_at_every_depth():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="number")

    # Act
    schema.add_property("address.geo.lat", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "properties": [
                    {
                        "name": "geo",
                        "logicalType": "object",
                        "properties": [{"name": "lat", "logicalType": "number"}],
                    }
                ],
            }
        ],
    }
    assert actual == expected


def test_add_property_should_create_missing_parent_marked_as_array_as_array_of_objects():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("friends[].name", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "friends",
                "logicalType": "array",
                "items": {
                    "logicalType": "object",
                    "properties": [{"name": "name", "logicalType": "string"}],
                },
            }
        ],
    }
    assert actual == expected


def test_add_property_should_create_missing_parent_marked_with_max_items_as_bounded_array():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("friends[10].name", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "friends",
                "logicalType": "array",
                "logicalTypeOptions": {"maxItems": 10},
                "items": {
                    "logicalType": "object",
                    "properties": [{"name": "name", "logicalType": "string"}],
                },
            }
        ],
    }
    assert actual == expected


def test_add_property_should_create_missing_parents_marked_as_arrays_at_every_depth():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("friends[].pets[2].name", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "friends",
                "logicalType": "array",
                "items": {
                    "logicalType": "object",
                    "properties": [
                        {
                            "name": "pets",
                            "logicalType": "array",
                            "logicalTypeOptions": {"maxItems": 2},
                            "items": {
                                "logicalType": "object",
                                "properties": [{"name": "name", "logicalType": "string"}],
                            },
                        }
                    ],
                },
            }
        ],
    }
    assert actual == expected


def test_add_property_should_add_array_of_property_type_when_name_marked_as_array():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("tags[]", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "tags",
                "logicalType": "array",
                "items": {"logicalType": "string"},
            }
        ],
    }
    assert actual == expected


def test_add_property_should_add_bounded_array_of_property_type_when_name_marked_with_max_items():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="integer")

    # Act
    schema.add_property("scores[3]", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "scores",
                "logicalType": "array",
                "logicalTypeOptions": {"maxItems": 3},
                "items": {"logicalType": "integer"},
            }
        ],
    }
    assert actual == expected


def test_add_property_should_keep_existing_parent_as_is():
    # Arrange
    schema = Schema(name="users").object("address", required=True, description="Home address")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("address.street", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "required": True,
                "description": "Home address",
                "properties": [{"name": "street", "logicalType": "string"}],
            }
        ],
    }
    assert actual == expected


def test_add_property_should_keep_existing_parent_as_is_when_marked_as_array():
    # Arrange
    schema = Schema(name="users").object("friends")
    prop = SchemaProperty(logicalType="string")

    # Act
    schema.add_property("friends[].name", prop)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "friends",
                "logicalType": "object",
                "properties": [{"name": "name", "logicalType": "string"}],
            }
        ],
    }
    assert actual == expected


def test_add_property_should_raise_schema_error_when_parent_cannot_hold_properties():
    # Arrange
    schema = Schema(name="users").string("address")
    prop = SchemaProperty(logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.add_property("address.street", prop)


def test_add_property_should_raise_schema_error_when_name_marked_as_nested_array():
    # Arrange
    schema = Schema(name="users")
    prop = SchemaProperty(logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.add_property("tags[][]", prop)


@pytest.mark.parametrize(
    "builder, expected",
    [
        (Schema.string, "string"),
        (Schema.integer, "integer"),
        (Schema.number, "number"),
        (Schema.boolean, "boolean"),
        (Schema.date, "date"),
        (Schema.timestamp, "timestamp"),
        (Schema.time, "time"),
        (Schema.object, "object"),
    ],
)
def test_builder_should_add_property_of_its_type(builder, expected):
    # Arrange
    schema = Schema(name="users")

    # Act
    builder(schema, "field")

    # Assert
    actual = schema["field"].logicalType
    assert actual == expected


@pytest.mark.parametrize(
    "shortcut, expected",
    [
        (
            Schema.time_millis,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "millis"}],
            },
        ),
        (
            Schema.time_micros,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "micros"}],
            },
        ),
        (
            Schema.time_nanos,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "nanos"}],
            },
        ),
        (
            Schema.timestamp_millis,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "millis"}],
            },
        ),
        (
            Schema.timestamp_micros,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "micros"}],
            },
        ),
        (
            Schema.timestamp_nanos,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "nanos"}],
            },
        ),
        (
            Schema.timestamp_ntz,
            {"logicalType": "timestamp", "logicalTypeOptions": {"timezone": False}},
        ),
        (Schema.int8, {"logicalType": "integer", "logicalTypeOptions": {"format": "i8"}}),
        (Schema.int16, {"logicalType": "integer", "logicalTypeOptions": {"format": "i16"}}),
        (Schema.int32, {"logicalType": "integer", "logicalTypeOptions": {"format": "i32"}}),
        (Schema.int64, {"logicalType": "integer", "logicalTypeOptions": {"format": "i64"}}),
        (Schema.int128, {"logicalType": "integer", "logicalTypeOptions": {"format": "i128"}}),
        (Schema.uint8, {"logicalType": "integer", "logicalTypeOptions": {"format": "u8"}}),
        (Schema.uint16, {"logicalType": "integer", "logicalTypeOptions": {"format": "u16"}}),
        (Schema.uint32, {"logicalType": "integer", "logicalTypeOptions": {"format": "u32"}}),
        (Schema.uint64, {"logicalType": "integer", "logicalTypeOptions": {"format": "u64"}}),
        (Schema.uint128, {"logicalType": "integer", "logicalTypeOptions": {"format": "u128"}}),
        (Schema.float32, {"logicalType": "number", "logicalTypeOptions": {"format": "f32"}}),
        (Schema.float64, {"logicalType": "number", "logicalTypeOptions": {"format": "f64"}}),
        (Schema.uuid, {"logicalType": "string", "logicalTypeOptions": {"format": "uuid"}}),
        (
            Schema.binary,
            {"logicalType": "string", "customProperties": [{"property": "binary", "value": True}]},
        ),
    ],
)
def test_shortcut_should_add_property_of_its_type(shortcut, expected):
    # Arrange
    schema = Schema(name="users")

    # Act
    shortcut(schema, "field")

    # Assert
    actual = schema["field"].model_dump(mode="json", exclude_unset=True, exclude={"name"})
    assert actual == expected


@pytest.mark.parametrize(
    "shortcut",
    [
        Schema.time_millis,
        Schema.timestamp_ntz,
        Schema.int32,
        Schema.float64,
        Schema.uuid,
        Schema.binary,
    ],
)
def test_shortcut_should_return_same_schema(shortcut):
    # Arrange
    schema = Schema(name="users")

    # Act
    result = shortcut(schema, "field")

    # Assert
    assert result is schema


def test_decimal_should_add_number_with_precision_and_scale():
    # Arrange
    schema = Schema(name="orders")

    # Act
    schema.decimal("price", precision=10, scale=2)

    # Assert
    actual = schema["price"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "price",
        "logicalType": "number",
        "customProperties": [
            {"property": "precision", "value": 10},
            {"property": "scale", "value": 2},
        ],
    }
    assert actual == expected


def test_decimal_should_add_number_without_scale_when_scale_is_not_given():
    # Arrange
    schema = Schema(name="orders")

    # Act
    schema.decimal("quantity", precision=5)

    # Assert
    actual = schema["quantity"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "quantity",
        "logicalType": "number",
        "customProperties": [{"property": "precision", "value": 5}],
    }
    assert actual == expected


def test_varchar_should_add_unbounded_string_when_length_is_not_given():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.varchar("nickname")

    # Assert
    actual = schema["nickname"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "nickname",
        "logicalType": "string",
    }
    assert actual == expected


def test_varchar_should_add_string_with_max_length():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.varchar("nickname", 20)

    # Assert
    actual = schema["nickname"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "nickname",
        "logicalType": "string",
        "logicalTypeOptions": {"maxLength": 20},
    }
    assert actual == expected


def test_char_should_add_string_of_length_one():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.char("grade")

    # Assert
    actual = schema["grade"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "grade",
        "logicalType": "string",
        "logicalTypeOptions": {"minLength": 1, "maxLength": 1},
    }
    assert actual == expected


def test_char_should_add_string_of_exact_length():
    # Arrange
    schema = Schema(name="users")

    # Act
    with pytest.warns(DeprecationWarning):
        schema.char("country", 2)

    # Assert
    actual = schema["country"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "country",
        "logicalType": "string",
        "logicalTypeOptions": {"minLength": 2, "maxLength": 2},
    }
    assert actual == expected


def test_char_should_warn_deprecation_when_length_is_not_one():
    # Arrange
    schema = Schema(name="users")

    # Act / Assert
    with pytest.warns(DeprecationWarning, match="`length` of `char` is deprecated"):
        schema.char("country", 2)


def test_fixed_should_add_binary_string_of_given_size():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.fixed("checksum", 16)

    # Assert
    actual = schema["checksum"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "checksum",
        "logicalType": "string",
        "customProperties": [
            {"property": "binary", "value": True},
            {"property": "typeSize", "value": 16},
        ],
    }
    assert actual == expected


def test_vector_should_add_vector_of_given_element_type_with_dimensions():
    # Arrange
    schema = Schema(name="documents")

    # Act
    schema.vector("embedding", of="bfloat16", dimensions=768)

    # Assert
    actual = schema["embedding"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "bfloat16", "dimensions": 768},
    }
    assert actual == expected


def test_vector_should_add_vector_of_float32_when_element_type_is_not_given():
    # Arrange
    schema = Schema(name="documents")

    # Act
    schema.vector("embedding", dimensions=768)

    # Assert
    actual = schema["embedding"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "float32", "dimensions": 768},
    }
    assert actual == expected


def test_vector_should_raise_schema_error_when_element_type_is_unknown():
    # Arrange
    schema = Schema(name="documents")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.vector("embedding", of="float8", dimensions=768)


def test_vector_should_raise_schema_error_when_dimensions_are_not_given():
    # Arrange
    schema = Schema(name="documents")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.vector("embedding", of="bfloat16")


@pytest.mark.parametrize("dimensions", [0, -1])
def test_vector_should_raise_schema_error_when_dimensions_are_below_one(dimensions):
    # Arrange
    schema = Schema(name="documents")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.vector("embedding", dimensions=dimensions)


def test_shortcut_should_set_attributes():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.uuid("id", required=True, description="User identifier")

    # Assert
    actual = schema["id"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "id",
        "logicalType": "string",
        "logicalTypeOptions": {"format": "uuid"},
        "required": True,
        "description": "User identifier",
    }
    assert actual == expected


def test_shortcut_should_keep_given_logical_type_options():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.uuid("id", logicalTypeOptions={"maxLength": 36})

    # Assert
    actual = schema["id"].logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    expected = {"maxLength": 36, "format": "uuid"}
    assert actual == expected


def test_shortcut_should_keep_given_logical_type_options_when_given_as_options_model():
    # Arrange
    schema = Schema(name="users")
    options = StringOptions(maxLength=36)

    # Act
    schema.uuid("id", logicalTypeOptions=options)

    # Assert
    actual = schema["id"].logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    expected = {"maxLength": 36, "format": "uuid"}
    assert actual == expected


@pytest.mark.parametrize(
    "shortcut, options, expected",
    [
        (Schema.uuid, {"format": "email"}, {"format": "uuid"}),
        (Schema.int8, {"format": "i64"}, {"format": "i8"}),
        (Schema.float32, {"format": "f64"}, {"format": "f32"}),
        (Schema.char, {"maxLength": 5}, {"minLength": 1, "maxLength": 1}),
        (Schema.timestamp_ntz, {"timezone": True}, {"timezone": False}),
    ],
)
def test_shortcut_should_override_given_logical_type_option_with_its_own(
    shortcut, options, expected
):
    # Arrange
    schema = Schema(name="users")

    # Act
    shortcut(schema, "field", logicalTypeOptions=options)

    # Assert
    actual = schema["field"].logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    assert actual == expected


@pytest.mark.parametrize(
    "builder, arguments, expected",
    [
        (
            Schema.string,
            {"minLength": 1, "maxLength": 50, "pattern": "^[a-z]+$"},
            {"minLength": 1, "maxLength": 50, "pattern": "^[a-z]+$"},
        ),
        (Schema.string, {"format": "email"}, {"format": "email"}),
        (Schema.integer, {"format": "i32", "multipleOf": 2}, {"format": "i32", "multipleOf": 2}),
        (
            Schema.integer,
            {"exclusiveMinimum": 0, "exclusiveMaximum": 10},
            {"exclusiveMinimum": 0, "exclusiveMaximum": 10},
        ),
        (
            Schema.number,
            {"format": "f32", "minimum": 0.5, "maximum": 9.5},
            {"format": "f32", "minimum": 0.5, "maximum": 9.5},
        ),
        (
            Schema.date,
            {"format": "yyyy-MM-dd", "minimum": "2026-01-01"},
            {"format": "yyyy-MM-dd", "minimum": "2026-01-01"},
        ),
        (
            Schema.timestamp,
            {"defaultTimezone": "UTC", "maximum": "2026-12-31T00:00:00Z"},
            {"defaultTimezone": "UTC", "maximum": "2026-12-31T00:00:00Z"},
        ),
        (Schema.time, {"exclusiveMaximum": "23:00:00"}, {"exclusiveMaximum": "23:00:00"}),
        (Schema.time_millis, {"minimum": "08:00:00"}, {"minimum": "08:00:00"}),
        (Schema.timestamp_millis, {"defaultTimezone": "UTC"}, {"defaultTimezone": "UTC"}),
        (
            Schema.timestamp_ntz,
            {"minimum": "2026-01-01T00:00:00"},
            {"minimum": "2026-01-01T00:00:00", "timezone": False},
        ),
        (Schema.int8, {"minimum": 1, "maximum": 9}, {"format": "i8", "minimum": 1, "maximum": 9}),
        (Schema.uint32, {"multipleOf": 4}, {"format": "u32", "multipleOf": 4}),
        (Schema.float64, {"exclusiveMinimum": 0}, {"format": "f64", "exclusiveMinimum": 0}),
        (Schema.decimal, {"precision": 10, "scale": 2, "minimum": 0}, {"minimum": 0}),
        (Schema.varchar, {"length": 20, "minLength": 3}, {"minLength": 3, "maxLength": 20}),
        (
            Schema.char,
            {"pattern": "^[A-F]$"},
            {"pattern": "^[A-F]$", "minLength": 1, "maxLength": 1},
        ),
        (Schema.binary, {"maxLength": 64}, {"maxLength": 64}),
        (
            Schema.object,
            {"minProperties": 1, "maxProperties": 5},
            {"minProperties": 1, "maxProperties": 5},
        ),
        (
            Schema.array,
            {"of": "string", "minItems": 1, "maxItems": 3, "uniqueItems": True},
            {"minItems": 1, "maxItems": 3, "uniqueItems": True},
        ),
        (
            Schema.vector,
            {"dimensions": 3, "distanceMetric": "cosine", "normalized": True},
            {
                "elementType": "float32",
                "dimensions": 3,
                "distanceMetric": "cosine",
                "normalized": True,
            },
        ),
        (
            Schema.vector,
            {"dimensions": 3, "embeddingModel": "fake-model", "embeddingModelVersion": "1"},
            {
                "elementType": "float32",
                "dimensions": 3,
                "embeddingModel": "fake-model",
                "embeddingModelVersion": "1",
            },
        ),
    ],
)
def test_builder_should_write_given_options(builder, arguments, expected):
    # Arrange
    schema = Schema(name="users")

    # Act
    builder(schema, "field", **arguments)

    # Assert
    actual = schema["field"].logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    assert actual == expected


def test_builder_should_prefer_given_option_over_logical_type_options():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.int8("age", minimum=1, logicalTypeOptions={"minimum": 5, "maximum": 9})

    # Assert
    actual = schema["age"].logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    expected = {"format": "i8", "minimum": 1, "maximum": 9}
    assert actual == expected


def test_array_should_add_array_of_given_type():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.array("tags", of="string")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "tags", "logicalType": "array", "items": {"logicalType": "string"}},
        ],
    }
    assert actual == expected


def test_map_should_add_map_with_string_keys():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.map("attributes", value="integer")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "attributes",
                "logicalType": "map",
                "map": {
                    "key": {"logicalType": "string"},
                    "value": {"logicalType": "integer"},
                },
            },
        ],
    }
    assert actual == expected


def test_map_should_add_map_with_given_key_type():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.map("scores", value="number", key="integer")

    # Assert
    actual = schema["scores"].map.key.logicalType
    expected = "integer"
    assert actual == expected


def test_schema_should_accept_names_that_differ_only_by_case():
    # Act
    result = Schema(
        name="users",
        properties=[
            SchemaProperty(name="name", logicalType="string"),
            SchemaProperty(name="Name", logicalType="string"),
        ],
    )

    # Assert
    actual = list(result.find_all_fields())
    expected = ["name", "Name"]
    assert actual == expected


def test_schema_should_raise_schema_error_when_built_with_duplicate_names():
    # Act / Assert
    with pytest.raises(SchemaError):
        Schema(
            name="users",
            properties=[
                SchemaProperty(name="name", logicalType="string"),
                SchemaProperty(name="name", logicalType="string"),
            ],
        )


def test_getitem_should_return_property_at_path():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age")

    # Act
    result = schema["profile.age"]

    # Assert
    actual = (
        result.name,
        result.logicalType,
    )
    expected = (
        "age",
        "integer",
    )
    assert actual == expected


def test_getitem_should_match_exact_case():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age").string("profile.Age")

    # Act
    result = schema["profile.Age"]

    # Assert
    actual = result.logicalType
    expected = "string"
    assert actual == expected


def test_getitem_should_accept_sequence_of_names():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age")

    # Act
    result = schema[["profile", "age"]]

    # Assert
    actual = result.name
    expected = "age"
    assert actual == expected


@pytest.mark.parametrize(
    "path",
    [
        "friends.name",
        "attributes.color",
    ],
)
def test_getitem_should_go_through_arrays_and_maps(path):
    # Arrange
    schema = (
        Schema(name="users")
        .array("friends", of="object")
        .string("friends.name")
        .map("attributes", value="object")
        .string("attributes.color")
    )

    # Act
    result = schema[path]

    # Assert
    actual = result.logicalType
    expected = "string"
    assert actual == expected


def test_getitem_should_raise_property_not_found_when_path_does_not_exist():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(PropertyNotFoundError):
        schema["email"]


def test_contains_should_pass_when_path_exists():
    # Arrange
    schema = Schema(name="users").array("friends", of="object").string("friends.name")

    # Act / Assert
    assert "friends.name" in schema


def test_contains_should_not_pass_when_path_does_not_exist():
    # Arrange
    schema = Schema(name="users").array("friends", of="object").string("friends.name")

    # Act / Assert
    assert "friends.email" not in schema


def test_remove_should_remove_property():
    # Arrange
    schema = Schema(name="users").string("name").string("email")

    # Act
    schema.remove("email")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["name"]
    assert actual == expected


def test_remove_should_return_same_schema():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act
    result = schema.remove("name")

    # Assert
    assert result is schema


def test_remove_should_remove_nested_property():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age").string("profile.city")

    # Act
    schema.remove("profile.age")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["profile", "profile.city"]
    assert actual == expected


def test_remove_should_raise_property_not_found_when_path_does_not_exist():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(PropertyNotFoundError):
        schema.remove("email")


def test_rename_property_should_rename_property():
    # Arrange
    schema = Schema(name="users").string("email", required=True, description="Contact email")

    # Act
    schema.rename_property("email", "email_address")

    # Assert
    actual = schema["email_address"].model_dump(mode="json", exclude_unset=True)
    expected = {
        "name": "email_address",
        "logicalType": "string",
        "required": True,
        "description": "Contact email",
    }
    assert actual == expected


def test_rename_property_should_return_same_schema():
    # Arrange
    schema = Schema(name="users").string("email")

    # Act
    result = schema.rename_property("email", "email_address")

    # Assert
    assert result is schema


def test_rename_property_should_rename_nested_property():
    # Arrange
    schema = Schema(name="users").object("profile").string("profile.bio").string("profile.city")

    # Act
    schema.rename_property("profile.bio", "biography")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["profile", "profile.biography", "profile.city"]
    assert actual == expected


def test_rename_property_should_rename_property_inside_array_of_objects():
    # Arrange
    schema = Schema(name="users").array("friends", of="object").integer("friends.age")

    # Act
    schema.rename_property("friends.age", "years")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["friends", "friends.years"]
    assert actual == expected


def test_rename_property_should_keep_nested_properties():
    # Arrange
    schema = Schema(name="users").object("profile").string("profile.bio")

    # Act
    schema.rename_property("profile", "details")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["details", "details.bio"]
    assert actual == expected


def test_rename_property_should_change_case_of_its_own_name():
    # Arrange
    schema = Schema(name="users").string("email")

    # Act
    schema.rename_property("email", "Email")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["Email"]
    assert actual == expected


def test_rename_property_should_accept_name_that_differs_only_by_case_from_a_sibling():
    # Arrange
    schema = Schema(name="users").string("name").string("email")

    # Act
    schema.rename_property("email", "NAME")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["name", "NAME"]
    assert actual == expected


def test_rename_property_should_raise_property_not_found_when_path_does_not_exist():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(PropertyNotFoundError):
        schema.rename_property("email", "email_address")


@pytest.mark.parametrize(
    "new_name, message",
    [
        ("name", "Duplicate property `name`"),
        ("", "Every nested property must have a name"),
    ],
)
def test_rename_property_should_raise_schema_error_when_new_name_is_invalid(new_name, message):
    # Arrange
    schema = Schema(name="users").string("name").string("email")

    # Act / Assert
    with pytest.raises(SchemaError, match=message):
        schema.rename_property("email", new_name)


def test_find_should_return_properties_matching_glob():
    # Arrange
    schema = (
        Schema(name="events")
        .string("payload.name")
        .string("payload.first_name")
        .string("payload.last_name")
    )

    # Act
    result = schema.find("payload.*_name")

    # Assert
    actual = list(result)
    expected = ["payload.first_name", "payload.last_name"]
    assert actual == expected


def test_find_all_fields_should_return_properties_by_path_with_parents_first():
    # Arrange
    schema = (
        Schema(name="users")
        .string("name")
        .object("profile")
        .integer("profile.age")
        .array("friends", of="object")
        .string("friends.name")
    )

    # Act
    result = schema.find_all_fields()

    # Assert
    actual = list(result)
    expected = ["name", "profile", "profile.age", "friends", "friends.name"]
    assert actual == expected


def test_flatten_should_return_properties_recursively_with_deprecation_warning():
    # Arrange
    schema = Schema(name="events").integer("id").string("payload.address.city")

    # Act
    with pytest.warns(DeprecationWarning, match=r"Use `find_all_fields\(\)` instead"):
        result = schema.flatten()

    # Assert
    actual = list(result)
    expected = ["id", "payload", "payload.address", "payload.address.city"]
    assert actual == expected


def test_find_primary_keys_should_return_primary_key_properties_by_path():
    # Arrange
    schema = Schema(name="orders").integer("id", primaryKey=True).string("status")

    # Act
    result = schema.find_primary_keys()

    # Assert
    actual = list(result)
    expected = ["id"]
    assert actual == expected


def test_find_partition_columns_should_return_partitioned_properties_by_path():
    # Arrange
    schema = Schema(name="events").integer("year", partitioned=True).string("name")

    # Act
    result = schema.find_partition_columns()

    # Assert
    actual = list(result)
    expected = ["year"]
    assert actual == expected


def test_find_fields_classified_as_should_return_properties_with_classification():
    # Arrange
    schema = (
        Schema(name="users")
        .string("email", classification="pii")
        .string("country", classification="public")
        .string("bio")
    )

    # Act
    result = schema.find_fields_classified_as("pii")

    # Assert
    actual = list(result)
    expected = ["email"]
    assert actual == expected


def test_find_required_fields_should_return_required_properties():
    # Arrange
    schema = Schema(name="users").integer("id", required=True).string("bio")

    # Act
    result = schema.find_required_fields()

    # Assert
    actual = list(result)
    expected = ["id"]
    assert actual == expected


def test_find_undocumented_fields_should_return_properties_without_description():
    # Arrange
    schema = Schema(name="users").integer("id", description="User id.").string("bio")

    # Act
    result = schema.find_undocumented_fields()

    # Assert
    actual = list(result)
    expected = ["bio"]
    assert actual == expected


def test_find_undocumented_fields_should_return_properties_with_blank_description():
    # Arrange
    schema = (
        Schema(name="users")
        .integer("id", description="User id.")
        .string("bio", description="")
        .string("nickname", description="   ")
    )

    # Act
    result = schema.find_undocumented_fields()

    # Assert
    actual = list(result)
    expected = ["bio", "nickname"]
    assert actual == expected


def test_find_primary_keys_should_order_by_position_with_unpositioned_last():
    # Arrange
    schema = (
        Schema(name="orders")
        .string("region", primaryKey=True)
        .integer("id", primaryKey=True, primaryKeyPosition=2)
        .string("code", primaryKey=True)
        .string("tenant_id", primaryKey=True, primaryKeyPosition=1)
    )

    # Act
    result = schema.find_primary_keys()

    # Assert
    actual = list(result)
    expected = ["tenant_id", "id", "region", "code"]
    assert actual == expected


def test_find_partition_columns_should_order_by_position_with_unpositioned_last():
    # Arrange
    schema = (
        Schema(name="events")
        .string("country", partitioned=True)
        .integer("month", partitioned=True, partitionKeyPosition=2)
        .string("city", partitioned=True)
        .integer("year", partitioned=True, partitionKeyPosition=1)
    )

    # Act
    result = schema.find_partition_columns()

    # Assert
    actual = list(result)
    expected = ["year", "month", "country", "city"]
    assert actual == expected


def test_find_primary_keys_should_find_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="orders")
        .object("customer")
        .integer("customer.id", primaryKey=True)
        .array("items", of="object")
        .integer("items.sku", primaryKey=True)
    )

    # Act
    result = schema.find_primary_keys()

    # Assert
    actual = list(result)
    expected = ["customer.id", "items.sku"]
    assert actual == expected


def test_find_partition_columns_should_find_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="events")
        .object("origin")
        .string("origin.country", partitioned=True)
        .array("tags", of="object")
        .string("tags.kind", partitioned=True)
    )

    # Act
    result = schema.find_partition_columns()

    # Assert
    actual = list(result)
    expected = ["origin.country", "tags.kind"]
    assert actual == expected


def test_find_fields_classified_as_should_find_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .object("profile")
        .string("profile.phone", classification="pii")
        .array("contacts", of="object")
        .string("contacts.email", classification="pii")
    )

    # Act
    result = schema.find_fields_classified_as("pii")

    # Assert
    actual = list(result)
    expected = ["profile.phone", "contacts.email"]
    assert actual == expected


def test_find_required_fields_should_find_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .object("profile")
        .string("profile.name", required=True)
        .array("contacts", of="object")
        .string("contacts.email", required=True)
    )

    # Act
    result = schema.find_required_fields()

    # Assert
    actual = list(result)
    expected = ["profile.name", "contacts.email"]
    assert actual == expected


def test_find_undocumented_fields_should_find_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .object("profile", description="User profile.")
        .string("profile.name", description="Full name.")
        .string("profile.phone")
        .array("contacts", of="object", description="User contacts.")
        .string("contacts.email")
    )

    # Act
    result = schema.find_undocumented_fields()

    # Assert
    actual = list(result)
    expected = ["profile.phone", "contacts.email"]
    assert actual == expected


def test_find_fields_classified_as_should_match_exact_case():
    # Arrange
    schema = (
        Schema(name="users")
        .string("email", classification="pii")
        .string("phone", classification="PII")
    )

    # Act
    result = schema.find_fields_classified_as("PII")

    # Assert
    actual = list(result)
    expected = ["phone"]
    assert actual == expected


def test_find_sensitive_candidates_should_return_sensitive_fields():
    # Arrange
    schema = (
        Schema(name="users")
        .string("Password")
        .string("card_number")
        .string("bank_account")
        .string("financial_account")
        .string("bio")
    )

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["Password", "card_number", "bank_account", "financial_account"]
    assert actual == expected


def test_find_pii_candidates_should_return_pii_fields():
    # Arrange
    schema = Schema(name="users").string("customerEmail").string("cpf").string("bio")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["customerEmail", "cpf"]
    assert actual == expected


@pytest.mark.parametrize(
    "field_name",
    [
        "national_identifier",
        "national_identity",
        "tax_identifier",
        "person_name",
        "demographic",
        "compensation",
    ],
)
def test_find_pii_candidates_should_return_fields_named_after_kind_of_personal_data(field_name):
    # Arrange
    schema = Schema(name="users").string(field_name)

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = [field_name]
    assert actual == expected


@pytest.mark.parametrize(
    "field_name",
    [
        "social_number",
        "social_sec_num",
        "soc_sec_no",
        "social_insurance_number",
    ],
)
def test_find_pii_candidates_should_return_social_number_spellings(field_name):
    # Arrange
    schema = Schema(name="users").string(field_name)

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = [field_name]
    assert actual == expected


@pytest.mark.parametrize("field_name", ["location", "account", "image"])
def test_find_pii_candidates_should_return_field_named_exactly_after_whole_name_word(field_name):
    # Arrange
    schema = Schema(name="users").string(field_name)

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = [field_name]
    assert actual == expected


@pytest.mark.parametrize("field_name", ["file_location", "account_id", "image_url"])
def test_find_pii_candidates_should_skip_whole_name_word_inside_longer_name(field_name):
    # Arrange
    schema = Schema(name="users").string(field_name)

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = result
    expected = {}
    assert actual == expected


def test_find_sensitive_candidates_should_skip_identity_documents():
    # Arrange
    schema = Schema(name="users").string("cpf").string("passport").string("Password")

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["Password"]
    assert actual == expected


def test_find_sensitive_candidates_should_return_field_named_exactly_health():
    # Arrange
    schema = Schema(name="users").string("health")

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["health"]
    assert actual == expected


def test_find_sensitive_candidates_should_skip_health_inside_longer_name():
    # Arrange
    schema = Schema(name="users").string("health_check")

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = result
    expected = {}
    assert actual == expected


def test_find_pii_candidates_should_return_empty_when_no_name_matches():
    # Arrange
    schema = Schema(name="users").string("bio").string("description")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = result
    expected = {}
    assert actual == expected


def test_find_sensitive_candidates_should_find_nested_fields_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .string("card_number")
        .object("account")
        .string("account.Password")
        .string("account.login_count")
    )

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["card_number", "account.Password"]
    assert actual == expected


def test_find_pii_candidates_should_find_nested_fields_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .string("customerEmail")
        .object("home")
        .string("home.zip_code")
        .string("home.rooms")
    )

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["customerEmail", "home.zip_code"]
    assert actual == expected


def test_find_pii_candidates_should_skip_objects():
    # Arrange
    schema = Schema(name="users").object("address").string("address.street")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["address.street"]
    assert actual == expected


def test_find_pii_candidates_should_skip_arrays_of_objects():
    # Arrange
    schema = Schema(name="users").array("addresses", of="object").string("addresses.street")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["addresses.street"]
    assert actual == expected


def test_find_pii_candidates_should_return_arrays_of_strings():
    # Arrange
    schema = Schema(name="users").array("phones", of="string")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["phones"]
    assert actual == expected


def test_find_sensitive_candidates_should_skip_classified_fields():
    # Arrange
    schema = (
        Schema(name="users").string("password", classification="restricted").string("card_number")
    )

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["card_number"]
    assert actual == expected


def test_find_pii_candidates_should_skip_classified_fields():
    # Arrange
    schema = Schema(name="users").string("email", classification="public").string("phone")

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["phone"]
    assert actual == expected


def test_find_sensitive_candidates_should_return_fields_also_matching_pii_terms():
    # Arrange
    schema = Schema(name="users").string("email_password").string("customerEmail")

    # Act
    result = schema.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["email_password"]
    assert actual == expected


def test_find_pii_candidates_should_skip_fields_matching_sensitive_terms():
    # Arrange
    schema = (
        Schema(name="users")
        .string("email_password")
        .string("financial_account")
        .string("customerEmail")
    )

    # Act
    result = schema.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["customerEmail"]
    assert actual == expected


def test_find_sensitive_candidates_should_add_term_given_as_string():
    # Arrange
    schema = Schema(name="users").string("Password").string("nr_matricula")

    # Act
    result = schema.find_sensitive_candidates(terms="matricula")

    # Assert
    actual = list(result)
    expected = ["Password", "nr_matricula"]
    assert actual == expected


def test_find_pii_candidates_should_add_terms_given_as_list():
    # Arrange
    schema = (
        Schema(name="users")
        .string("nr_matricula")
        .string("codigo_interno")
        .string("cpf")
        .string("bio")
    )

    # Act
    result = schema.find_pii_candidates(terms=["matricula", "codigo_interno"])

    # Assert
    actual = list(result)
    expected = ["nr_matricula", "codigo_interno", "cpf"]
    assert actual == expected


def test_find_pii_candidates_should_normalize_given_terms():
    # Arrange
    schema = Schema(name="users").string("codigo_interno")

    # Act
    result = schema.find_pii_candidates(terms="Codigo Interno")

    # Assert
    actual = list(result)
    expected = ["codigo_interno"]
    assert actual == expected


def test_auto_classify_should_classify_candidates_by_level():
    # Arrange
    schema = Schema(name="users").string("Password").string("cpf")

    # Act
    schema.auto_classify()

    # Assert
    actual = {path: field.classification for path, field in schema.find_all_fields().items()}
    expected = {
        "Password": "sensitive",
        "cpf": "pii",
    }
    assert actual == expected


def test_auto_classify_should_leave_unmatched_fields_unclassified():
    # Arrange
    schema = Schema(name="users").string("bio").string("description")

    # Act
    schema.auto_classify()

    # Assert
    actual = {path: field.classification for path, field in schema.find_all_fields().items()}
    expected = {
        "bio": None,
        "description": None,
    }
    assert actual == expected


def test_auto_classify_should_return_same_schema():
    # Arrange
    schema = Schema(name="users").string("cpf")

    # Act
    result = schema.auto_classify()

    # Assert
    assert result is schema


def test_auto_classify_should_keep_existing_classification():
    # Arrange
    schema = Schema(name="users").string("email", classification="public").string("cpf")

    # Act
    schema.auto_classify()

    # Assert
    actual = {path: field.classification for path, field in schema.find_all_fields().items()}
    expected = {
        "email": "public",
        "cpf": "pii",
    }
    assert actual == expected


def test_auto_classify_should_classify_nested_fields():
    # Arrange
    schema = (
        Schema(name="users")
        .object("address")
        .string("address.street")
        .object("account")
        .string("account.Password")
    )

    # Act
    schema.auto_classify()

    # Assert
    actual = {path: field.classification for path, field in schema.find_all_fields().items()}
    expected = {
        "address": None,
        "address.street": "pii",
        "account": None,
        "account.Password": "sensitive",
    }
    assert actual == expected


def test_find_primary_keys_should_return_empty_when_schema_has_no_properties():
    # Arrange
    schema = Schema(name="orders")

    # Act
    result = schema.find_primary_keys()

    # Assert
    actual = result
    expected = {}
    assert actual == expected


def test_summary_should_report_primary_keys_partitions_and_required():
    # Arrange
    schema = (
        Schema(name="users")
        .integer("id", primaryKey=True, required=True)
        .integer("year", partitioned=True)
        .string("email", classification="pii")
    )

    # Act
    result = schema.summary()

    # Assert
    actual = result
    expected = {
        "fields": 3,
        "primary_keys": ["id"],
        "partitions": ["year"],
        "required": ["id"],
        "pii": ["email"],
    }
    assert actual == expected


def test_summary_should_report_nested_properties_by_full_path():
    # Arrange
    schema = (
        Schema(name="users")
        .object("address")
        .string("address.street", required=True, classification="pii")
        .string("address.country", partitioned=True)
        .array("contacts", of="object")
        .integer("contacts.id", primaryKey=True)
    )

    # Act
    result = schema.summary()

    # Assert
    actual = result
    expected = {
        "fields": 5,
        "primary_keys": ["contacts.id"],
        "partitions": ["address.country"],
        "required": ["address.street"],
        "pii": ["address.street"],
    }
    assert actual == expected


def test_summary_should_group_paths_by_each_classification():
    # Arrange
    schema = (
        Schema(name="users")
        .string("email", classification="pii")
        .string("country", classification="public")
        .string("salary", classification="confidential")
        .object("address")
        .string("address.street", classification="pii")
        .string("address.city", classification="public")
        .string("bio")
    )

    # Act
    result = schema.summary()

    # Assert
    actual = result
    expected = {
        "fields": 7,
        "primary_keys": [],
        "partitions": [],
        "required": [],
        "pii": ["email", "address.street"],
        "public": ["country", "address.city"],
        "confidential": ["salary"],
    }
    assert actual == expected


def test_summary_should_return_empty_lists_when_schema_has_no_properties():
    # Arrange
    schema = Schema(name="users")

    # Act
    result = schema.summary()

    # Assert
    actual = result
    expected = {
        "fields": 0,
        "primary_keys": [],
        "partitions": [],
        "required": [],
    }
    assert actual == expected


def test_sort_should_sort_properties_by_name_ignoring_case_at_every_level():
    # Arrange
    schema = (
        Schema(name="users")
        .string("name")
        .object("Address")
        .string("Address.zip")
        .string("Address.City")
    )

    # Act
    result = schema.sort()

    # Assert
    actual = (
        result is schema,
        list(schema.find_all_fields()),
    )
    expected = (
        True,
        ["Address", "Address.City", "Address.zip", "name"],
    )
    assert actual == expected


def test_normalize_field_names_should_rename_properties_to_snake_case_by_default():
    # Arrange
    schema = Schema(name="users").object("HomeAddress").string("HomeAddress.ZipCode")

    # Act
    result = schema.normalize_field_names()

    # Assert
    actual = (
        result is schema,
        list(schema.find_all_fields()),
    )
    expected = (
        True,
        ["home_address", "home_address.zip_code"],
    )
    assert actual == expected


def test_normalize_field_names_should_rename_properties_to_given_case():
    # Arrange
    schema = Schema(name="users").object("home_address").string("home_address.zip_code")

    # Act
    schema.normalize_field_names("camel")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["homeAddress", "homeAddress.zipCode"]
    assert actual == expected


def test_normalize_field_names_should_preserve_schema_name():
    # Arrange
    schema = Schema(name="orders.created.v1").string("First Name")

    # Act
    result = schema.normalize_field_names()

    # Assert
    actual = result.name
    expected = "orders.created.v1"
    assert actual == expected


def test_normalize_field_names_should_raise_schema_error_when_case_is_unknown():
    # Arrange
    schema = Schema(name="users").string("FirstName")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.normalize_field_names("title")


@pytest.mark.parametrize(
    "first, second, duplicate",
    [
        ("FirstName", "first_name", "first_name"),
        ("%", "$", "_"),
    ],
)
def test_normalize_field_names_should_raise_schema_error_when_siblings_collide(
    first, second, duplicate
):
    # Arrange
    schema = Schema(name="users").string(first).string(second)

    # Act / Assert
    with pytest.raises(SchemaError, match=f"Duplicate property `{duplicate}`"):
        schema.normalize_field_names()


def test_root_should_hold_schema_properties_as_object():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act
    result = schema.root

    # Assert
    actual = (
        result.logicalType,
        [child.name for child in result.children()],
    )
    expected = (
        "object",
        ["name"],
    )
    assert actual == expected


def test_root_should_edit_schema():
    # Arrange
    schema = Schema(name="users")

    # Act
    schema.root.add(SchemaProperty(name="name", logicalType="string"))

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["name"]
    assert actual == expected


def test_clone_should_copy_schema():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age")

    # Act
    result = schema.clone()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "profile",
                "logicalType": "object",
                "properties": [{"name": "age", "logicalType": "integer"}],
            }
        ],
    }
    assert actual == expected


def test_clone_should_be_independent_from_original():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age")

    # Act
    result = schema.clone()
    result.remove("profile.age")

    # Assert
    actual = list(schema.find_all_fields())
    expected = ["profile", "profile.age"]
    assert actual == expected


def test_rename_should_change_name():
    # Arrange
    schema = Schema(name="users")

    # Act
    result = schema.rename("customers")

    # Assert
    actual = (
        result is schema,
        schema.name,
    )
    expected = (
        True,
        "customers",
    )
    assert actual == expected


def test_show_should_print_schema_as_yaml(capsys):
    # Arrange
    schema = Schema(name="users").string("name", required=True)

    # Act
    schema.show()

    # Assert
    actual = capsys.readouterr().out
    expected = "name: users\nproperties:\n- name: name\n  logicalType: string\n  required: true\n\n"
    assert actual == expected


def test_show_should_color_yaml_with_solarized_dark_by_default(capsys, monkeypatch):
    # Arrange
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("COLORTERM", "truecolor")
    schema = Schema(name="customers")

    # Act
    schema.show()

    # Assert
    actual = capsys.readouterr().out
    expected = (
        "\x1b[38;2;38;139;210;49mname\x1b[0m"
        "\x1b[38;2;131;148;150;49m:\x1b[0m"
        "\x1b[38;2;131;148;150;49m \x1b[0m"
        "\x1b[38;2;42;161;152;49mcustomers\x1b[0m\n\n"
    )
    assert actual == expected


@pytest.mark.parametrize(
    "theme, expected",
    [
        (
            "dracula",
            "\x1b[38;2;255;121;198;49mname\x1b[0m"
            "\x1b[38;2;248;248;242;49m:\x1b[0m"
            "\x1b[38;2;248;248;242;49m \x1b[0m"
            "\x1b[38;2;189;147;249;49mcustomers\x1b[0m\n\n",
        ),
        (
            "ansi_dark",
            "\x1b[94;49mname\x1b[0m"
            "\x1b[49m:\x1b[0m"
            "\x1b[90;49m \x1b[0m"
            "\x1b[33;49mcustomers\x1b[0m\n\n",
        ),
    ],
)
def test_show_should_color_yaml_with_given_theme(capsys, monkeypatch, theme, expected):
    # Arrange
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("COLORTERM", "truecolor")
    schema = Schema(name="customers")

    # Act
    schema.show(theme)

    # Assert
    actual = capsys.readouterr().out
    assert actual == expected


@pytest.mark.parametrize("theme", ["dracula", "solarized-light"])
def test_show_should_print_plain_yaml_without_color_for_any_theme(capsys, monkeypatch, theme):
    # Arrange
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    schema = Schema(name="customers")

    # Act
    schema.show(theme)

    # Assert
    actual = capsys.readouterr().out
    expected = "name: customers\n\n"
    assert actual == expected


def test_show_should_raise_schema_error_when_theme_is_unknown():
    # Arrange
    schema = Schema(name="customers")

    # Act / Assert
    with pytest.raises(SchemaError, match="Invalid value 'draculaa'. Must be one of:"):
        schema.show("draculaa")


def test_show_summary_should_print_summary_as_yaml(capsys):
    # Arrange
    schema = (
        Schema(name="users")
        .integer("id", primaryKey=True, required=True)
        .string("email", classification="pii")
    )

    # Act
    schema.show_summary()

    # Assert
    actual = capsys.readouterr().out
    expected = "fields: 2\nprimary_keys:\n- id\npartitions: []\nrequired:\n- id\npii:\n- email\n\n"
    assert actual == expected


def test_show_summary_should_raise_schema_error_when_theme_is_unknown():
    # Arrange
    schema = Schema(name="users")

    # Act / Assert
    with pytest.raises(SchemaError, match="Invalid value 'draculaa'. Must be one of:"):
        schema.show_summary("draculaa")


def test_evolve_should_add_observed_property_as_optional():
    # Arrange
    contract = Schema(name="contract").string("id", required=True)
    observed = Schema(name="observed").string("id").string("email", required=True)

    # Act
    result = contract.evolve(observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "string", "required": True},
            {"name": "email", "logicalType": "string", "required": False},
        ],
    }
    assert actual == expected


def test_evolve_should_not_promote_integer_by_default():
    # Arrange
    contract = Schema(name="contract").integer("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = contract.evolve(observed)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer"},
        ],
    }
    assert actual == expected


def test_evolve_should_promote_integer_when_numeric_promotion_is_allowed():
    # Arrange
    contract = Schema(name="contract").integer("id")
    observed = Schema(name="observed").int64("id")

    # Act
    result = contract.evolve(observed, allow_numeric_promotion=True)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "contract",
        "properties": [
            {"name": "id", "logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
        ],
    }
    assert actual == expected


def test_evolve_should_keep_contract_order_by_default():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("phone").string("id")

    # Act
    result = contract.evolve(observed)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["id", "email", "name", "phone"]
    assert actual == expected


def test_evolve_should_keep_observed_order_when_requested():
    # Arrange
    contract = Schema(name="contract").string("id").string("email").string("name")
    observed = Schema(name="observed").string("name").string("phone").string("id")

    # Act
    result = contract.evolve(observed, keep_observed_order=True)

    # Assert
    actual = list(result.find_all_fields())
    expected = ["name", "phone", "id", "email"]
    assert actual == expected


def test_document_from_should_copy_contract_documentation():
    # Arrange
    observed = Schema(name="observed").integer("id")
    contract = Schema(name="contract").string("id", description="Customer identifier")

    # Act
    result = observed.document_from(contract)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "observed",
        "properties": [
            {"name": "id", "logicalType": "integer", "description": "Customer identifier"},
        ],
    }
    assert actual == expected


def test_to_format_should_convert_schema_to_format():
    # Arrange
    schema = Schema(name="users").integer("id", physicalType="long", required=True)

    # Act
    result = schema.to_format("spark")

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [{"name": "id", "type": "integer", "nullable": False, "metadata": {}}],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_to_format_should_pass_options_to_format():
    # Arrange
    schema = Schema(name="users").time("starts_at")

    # Act
    result = schema.to_format("spark", time_type="time")

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [{"name": "starts_at", "type": "time(6)", "nullable": True, "metadata": {}}],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_to_format_should_raise_schema_error_when_format_is_unsupported():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act / Assert
    with pytest.raises(SchemaError):
        schema.to_format("protobuf")


def test_from_format_should_create_schema_from_format():
    # Arrange
    spark_schema = {
        "type": "struct",
        "fields": [{"name": "id", "type": "long", "nullable": False, "metadata": {}}],
    }

    # Act
    result = Schema.from_format("spark", spark_schema)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "properties": [
            {
                "name": "id",
                "logicalType": "integer",
                "physicalType": "long",
                "logicalTypeOptions": {"format": "i64"},
                "required": True,
            },
        ],
    }
    assert actual == expected


def test_from_format_should_raise_schema_error_when_format_is_unsupported():
    # Act / Assert
    with pytest.raises(SchemaError):
        Schema.from_format("protobuf", {})


def test_to_spark_should_convert_schema_to_spark():
    # Arrange
    schema = Schema(name="users").string("name", physicalType="string")

    # Act
    result = schema.to_spark()

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [{"name": "name", "type": "string", "nullable": True, "metadata": {}}],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_to_spark_should_write_time_as_timestamp_ntz_by_default():
    # Arrange
    schema = Schema(name="users").time("starts_at")

    # Act
    result = schema.to_spark()

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [
            {
                "name": "starts_at",
                "type": "timestamp_ntz",
                "nullable": True,
                "metadata": {"logicalType": "time"},
            }
        ],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_to_spark_should_write_time_as_given_time_type():
    # Arrange
    schema = Schema(name="users").time("starts_at")

    # Act
    result = schema.to_spark(time_type="time")

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [{"name": "starts_at", "type": "time(6)", "nullable": True, "metadata": {}}],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_to_spark_should_accept_time_type_member():
    # Arrange
    schema = Schema(name="users").time("starts_at")

    # Act
    result = schema.to_spark(time_type=SparkTimeType.LONG)

    # Assert
    actual = result
    expected = {
        "type": "struct",
        "fields": [
            {
                "name": "starts_at",
                "type": "long",
                "nullable": True,
                "metadata": {"logicalType": "time"},
            }
        ],
        "metadata": {"name": "users"},
    }
    assert actual == expected


def test_from_spark_should_create_schema_from_spark():
    # Arrange
    spark_schema = {
        "type": "struct",
        "fields": [{"name": "name", "type": "string", "nullable": True, "metadata": {}}],
    }

    # Act
    result = Schema.from_spark(spark_schema)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "properties": [{"name": "name", "logicalType": "string", "physicalType": "string"}],
    }
    assert actual == expected


def test_from_spark_should_ignore_unknown_options():
    # Arrange
    spark_schema = {
        "type": "struct",
        "fields": [{"name": "name", "type": "string", "nullable": True, "metadata": {}}],
    }

    # Act
    result = Schema.from_spark(spark_schema, unknown_option="ignored")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "properties": [{"name": "name", "logicalType": "string", "physicalType": "string"}],
    }
    assert actual == expected


def test_to_avro_should_convert_schema_to_avro():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act
    result = schema.to_avro()

    # Assert
    actual = result
    expected = {
        "type": "record",
        "name": "users",
        "fields": [{"name": "name", "type": ["null", "string"], "default": None}],
    }
    assert actual == expected


def test_to_avro_should_ignore_unknown_options():
    # Arrange
    schema = Schema(name="users").string("name")

    # Act
    result = schema.to_avro(unknown_option="ignored")

    # Assert
    actual = result
    expected = {
        "type": "record",
        "name": "users",
        "fields": [{"name": "name", "type": ["null", "string"], "default": None}],
    }
    assert actual == expected


def test_from_avro_should_create_schema_from_avro():
    # Arrange
    avro_schema = {
        "type": "record",
        "name": "users",
        "fields": [{"name": "name", "type": ["null", "string"], "default": None}],
    }

    # Act
    result = Schema.from_avro(avro_schema)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "name", "logicalType": "string", "physicalType": '["null", "string"]'}
        ],
    }
    assert actual == expected


def test_from_avro_should_ignore_unknown_options():
    # Arrange
    avro_schema = {
        "type": "record",
        "name": "users",
        "fields": [{"name": "name", "type": ["null", "string"], "default": None}],
    }

    # Act
    result = Schema.from_avro(avro_schema, unknown_option="ignored")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "name", "logicalType": "string", "physicalType": '["null", "string"]'}
        ],
    }
    assert actual == expected


def test_from_file_should_load_schema_written_by_to_yaml(tmp_path):
    # Arrange
    schema = (
        Schema(name="users", description="Registered users")
        .string("name", required=True)
        .array("friends", of="object")
        .string("friends.name", classification="pii")
        .map("attributes", value="integer")
    )
    path = tmp_path / "users.yaml"
    path.write_text(schema.to_yaml())

    # Act
    result = Schema.from_file(str(path))

    # Assert
    actual = result
    expected = (
        Schema(name="users", description="Registered users")
        .string("name", required=True)
        .array("friends", of="object")
        .string("friends.name", classification="pii")
        .map("attributes", value="integer")
    )
    assert actual == expected


def test_schema_should_default_physical_type_to_table():
    # Act
    result = Schema(name="orders")

    # Assert
    actual = result.physicalType
    expected = "table"
    assert actual == expected


def test_to_yaml_should_write_only_set_attributes():
    # Arrange
    schema = Schema(name="orders").integer("id")

    # Act
    result = schema.to_yaml()

    # Assert
    actual = result
    expected = "name: orders\nproperties:\n- name: id\n  logicalType: integer\n"
    assert actual == expected


def test_to_yaml_should_write_only_set_options():
    # Arrange
    schema = Schema(name="orders").integer("id", logicalTypeOptions={"minimum": 1})

    # Act
    result = schema.to_yaml()

    # Assert
    actual = result
    expected = (
        "name: orders\n"
        "properties:\n"
        "- name: id\n"
        "  logicalType: integer\n"
        "  logicalTypeOptions:\n"
        "    minimum: 1\n"
    )
    assert actual == expected


@pytest.mark.parametrize(
    "context, expected",
    [
        ("Use for revenue questions", "Use for revenue questions"),
        (
            {"instructions": "Use for revenue questions"},
            Context(instructions="Use for revenue questions"),
        ),
    ],
    ids=["text", "object"],
)
def test_schema_should_accept_context_as_text_or_object(context, expected):
    # Act
    result = Schema(name="orders", context=context)

    # Assert
    actual = result.context
    assert actual == expected


def test_schema_should_accept_object_logical_type():
    # Act
    result = Schema(name="orders", logicalType="object")

    # Assert
    actual = result.logicalType
    expected = "object"
    assert actual == expected


def test_schema_should_raise_model_error_when_logical_type_is_not_object():
    # Act / Assert
    with pytest.raises(ModelError):
        Schema(name="orders", logicalType="string")


def test_to_yaml_should_round_trip_full_document():
    # Arrange
    schema = Schema.from_yaml(
        """
        name: orders
        physicalName: tb_orders
        description: Orders placed by customers
        dataGranularityDescription: One row per order
        tags: [sales]
        synonyms:
          - synonym: purchases
        authoritativeDefinitions:
          - url: https://example.com/orders
            type: businessDefinition
        customProperties:
          - property: owner
            value: sales
        context:
          instructions: Use for revenue questions
          verifiedStatements:
            - question: How many orders?
              answer: Count the rows
          constraints:
            - constraint: Do not expose customer_id
        relationships:
          - from: orders.customer_id
            to: customers.id
        quality:
          - type: library
            metric: rowCount
            mustBeGreaterThan: 0
        properties:
          - name: id
            logicalType: integer
            physicalType: bigint
            required: true
            primaryKey: true
            primaryKeyPosition: 1
            logicalTypeOptions:
              format: i64
              minimum: 1
          - name: customer_id
            logicalType: integer
            relationships:
              - to: customers.id
            quality:
              - type: sql
                query: select count(*) from orders where customer_id is null
                mustBe: 0
          - name: status
            logicalType: string
            enum:
              - value: open
                label: Open
              - value: closed
            examples: [open]
          - name: items
            logicalType: array
            logicalTypeOptions:
              minItems: 1
            items:
              logicalType: object
              properties:
                - name: sku
                  logicalType: string
          - name: attributes
            logicalType: map
            map:
              key:
                logicalType: string
              value:
                logicalType: string
        """
    )

    # Act
    result = Schema.from_yaml(schema.to_yaml())

    # Assert
    actual = result
    expected = schema
    assert actual == expected


def test_model_dump_should_write_back_odcs_document():
    # Arrange
    odcs_schema = {
        "name": "orders",
        "physicalName": "tb_orders",
        "description": "Orders placed by customers",
        "tags": ["sales"],
        "synonyms": [{"synonym": "purchases"}],
        "authoritativeDefinitions": [
            {"url": "https://example.com/orders", "type": "businessDefinition"}
        ],
        "customProperties": [{"property": "owner", "value": "sales"}],
        "context": {"instructions": "Use for revenue questions"},
        "relationships": [{"from": "orders.customer_id", "to": "customers.id"}],
        "quality": [{"type": "library", "metric": "rowCount", "mustBeGreaterThan": 0}],
        "properties": [
            {
                "name": "id",
                "logicalType": "integer",
                "physicalType": "bigint",
                "required": True,
                "primaryKey": True,
                "primaryKeyPosition": 1,
                "logicalTypeOptions": {"format": "i64", "minimum": 1},
            },
            {
                "name": "customer_id",
                "logicalType": "integer",
                "relationships": [{"to": "customers.id"}],
            },
            {
                "name": "status",
                "logicalType": "string",
                "enum": [{"value": "open", "label": "Open"}, {"value": "closed"}],
            },
            {
                "name": "items",
                "logicalType": "array",
                "items": {
                    "logicalType": "object",
                    "properties": [{"name": "sku", "logicalType": "string"}],
                },
            },
            {
                "name": "attributes",
                "logicalType": "map",
                "map": {"key": {"logicalType": "string"}, "value": {"logicalType": "string"}},
            },
        ],
    }
    schema = Schema.model_validate(odcs_schema)

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result
    expected = {
        "name": "orders",
        "physicalName": "tb_orders",
        "description": "Orders placed by customers",
        "tags": ["sales"],
        "synonyms": [{"synonym": "purchases"}],
        "authoritativeDefinitions": [
            {"url": "https://example.com/orders", "type": "businessDefinition"}
        ],
        "customProperties": [{"property": "owner", "value": "sales"}],
        "context": {"instructions": "Use for revenue questions"},
        "relationships": [{"from": "orders.customer_id", "to": "customers.id"}],
        "quality": [{"type": "library", "metric": "rowCount", "mustBeGreaterThan": 0}],
        "properties": [
            {
                "name": "id",
                "logicalType": "integer",
                "physicalType": "bigint",
                "required": True,
                "primaryKey": True,
                "primaryKeyPosition": 1,
                "logicalTypeOptions": {"format": "i64", "minimum": 1},
            },
            {
                "name": "customer_id",
                "logicalType": "integer",
                "relationships": [{"to": "customers.id"}],
            },
            {
                "name": "status",
                "logicalType": "string",
                "enum": [{"value": "open", "label": "Open"}, {"value": "closed"}],
            },
            {
                "name": "items",
                "logicalType": "array",
                "items": {
                    "logicalType": "object",
                    "properties": [{"name": "sku", "logicalType": "string"}],
                },
            },
            {
                "name": "attributes",
                "logicalType": "map",
                "map": {"key": {"logicalType": "string"}, "value": {"logicalType": "string"}},
            },
        ],
    }
    assert actual == expected


def test_model_dump_should_conform_to_odcs_schema_object():
    # Arrange
    spec = json.loads(Path("tests/mocks/schemas/odcs-json-schema-v3.2.0.json").read_text())
    validator = jsonschema.Draft201909Validator(
        {"$ref": "#/$defs/SchemaObject", "$defs": spec["$defs"]}
    )
    schema = (
        Schema(name="customers")
        .integer("id", required=True)
        .string("name")
        .object("address")
        .string("address.city")
        .array("tags", of="string")
        .map("scores", value="integer")
    )

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = [error.message for error in validator.iter_errors(result)]
    expected = []
    assert actual == expected


def test_model_dump_should_conform_to_odcs_schema_object_with_vector():
    # Arrange
    spec = json.loads(Path("tests/mocks/schemas/odcs-json-schema-v3.2.0.json").read_text())
    validator = jsonschema.Draft201909Validator(
        {"$ref": "#/$defs/SchemaObject", "$defs": spec["$defs"]}
    )
    schema = Schema(name="documents").vector("embedding", dimensions=768)

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = [error.message for error in validator.iter_errors(result)]
    expected = []
    assert actual == expected


def test_model_dump_should_conform_to_odcs_schema_object_with_every_section():
    # Arrange
    spec = json.loads(Path("tests/mocks/schemas/odcs-json-schema-v3.2.0.json").read_text())
    validator = jsonschema.Draft201909Validator(
        {"$ref": "#/$defs/SchemaObject", "$defs": spec["$defs"]}
    )
    schema = Schema.from_yaml(
        """
        name: orders
        physicalName: tb_orders
        description: Orders placed by customers
        dataGranularityDescription: One row per order
        tags: [sales]
        synonyms:
          - synonym: purchases
        authoritativeDefinitions:
          - url: https://example.com/orders
            type: businessDefinition
        customProperties:
          - property: owner
            value: sales
        context:
          instructions: Use for revenue questions
          verifiedStatements:
            - question: How many orders?
              answer: Count the rows
          constraints:
            - constraint: Do not expose customer_id
        relationships:
          - from: orders.customer_id
            to: customers.id
        quality:
          - type: library
            metric: rowCount
            mustBeGreaterThan: 0
        properties:
          - name: id
            logicalType: integer
            physicalType: bigint
            required: true
            primaryKey: true
            primaryKeyPosition: 1
            logicalTypeOptions:
              format: i64
              minimum: 1
          - name: customer_id
            logicalType: integer
            relationships:
              - to: customers.id
            quality:
              - type: sql
                query: select count(*) from orders where customer_id is null
                mustBe: 0
          - name: status
            logicalType: string
            enum:
              - value: open
                label: Open
              - value: closed
            examples: [open]
          - name: items
            logicalType: array
            logicalTypeOptions:
              minItems: 1
            items:
              logicalType: object
              properties:
                - name: sku
                  logicalType: string
          - name: attributes
            logicalType: map
            map:
              key:
                logicalType: string
              value:
                logicalType: string
        """
    )

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = [error.message for error in validator.iter_errors(result)]
    expected = []
    assert actual == expected


def test_schema_should_write_namespace_as_custom_property():
    # Arrange
    schema = Schema(name="users", namespace="com.acme")

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result
    expected = {
        "name": "users",
        "customProperties": [{"property": "namespace", "value": "com.acme"}],
    }
    assert actual == expected


def test_schema_should_take_namespace_from_custom_property():
    # Act
    result = Schema(
        name="users",
        customProperties=[{"property": "namespace", "value": "com.acme"}],
    )

    # Assert
    actual = result.namespace
    expected = "com.acme"
    assert actual == expected


def test_model_dump_should_write_convention_fields_of_properties_once():
    # Arrange
    schema = Schema(name="users").object("address", typeName="Address")

    # Act
    result = schema.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "customProperties": [{"property": "typeName", "value": "Address"}],
            }
        ],
    }
    assert actual == expected


def test_schema_should_raise_schema_error_when_relationship_lacks_from():
    # Act / Assert
    with pytest.raises(SchemaError, match="A schema relationship needs both `from` and `to`"):
        Schema(name="orders", relationships=[{"to": "customers.id"}])

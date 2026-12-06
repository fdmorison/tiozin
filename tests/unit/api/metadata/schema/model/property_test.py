import pytest

from tiozin.api.metadata.schema.model import (
    ArrayOptions,
    Case,
    DateOptions,
    IntegerOptions,
    LogicalType,
    Map,
    NumberOptions,
    ObjectOptions,
    SchemaProperty,
    SemanticType,
    StringOptions,
    TimestampOptions,
    VectorOptions,
)
from tiozin.exceptions import ModelError, PropertyNotFoundError, SchemaError


def test_effective_type_should_return_logical_type():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    result = prop.effective_type()

    # Assert
    actual = result
    expected = "integer"
    assert actual == expected


def test_effective_type_should_return_enum_when_logical_type_is_plain_string():
    # Arrange
    prop = SchemaProperty.model_construct(name="attributes", logicalType="map")

    # Act
    result = prop.effective_type()

    # Assert
    assert result is LogicalType.MAP


@pytest.mark.parametrize(
    "prop, expected",
    [
        (SchemaProperty(name="tags", items=SchemaProperty(logicalType="string")), "array"),
        (
            SchemaProperty(
                name="attributes",
                map=Map(
                    key=SchemaProperty(logicalType="string"),
                    value=SchemaProperty(logicalType="string"),
                ),
            ),
            "map",
        ),
        (SchemaProperty(name="profile", properties=[]), "object"),
    ],
)
def test_effective_type_should_infer_type_from_structure(prop, expected):
    # Act
    result = prop.effective_type()

    # Assert
    actual = result
    assert actual == expected


def test_effective_type_should_return_none_when_property_has_no_type():
    # Arrange
    prop = SchemaProperty(name="anything")

    # Act
    result = prop.effective_type()

    # Assert
    assert result is None


@pytest.mark.parametrize(
    "prop",
    [
        SchemaProperty(name="profile", logicalType="object"),
        SchemaProperty(
            name="friends", logicalType="array", items=SchemaProperty(logicalType="object")
        ),
        SchemaProperty(
            name="attributes",
            logicalType="map",
            map=Map(
                key=SchemaProperty(logicalType="string"), value=SchemaProperty(logicalType="object")
            ),
        ),
    ],
)
def test_is_composite_should_pass_when_property_holds_objects(prop):
    # Act / Assert
    assert prop.is_composite()


@pytest.mark.parametrize(
    "prop",
    [
        SchemaProperty(name="name", logicalType="string"),
        SchemaProperty(
            name="tags", logicalType="array", items=SchemaProperty(logicalType="string")
        ),
    ],
)
def test_is_composite_should_not_pass_when_property_holds_no_objects(prop):
    # Act / Assert
    assert not prop.is_composite()


def test_children_should_return_nested_properties():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="age", logicalType="integer"),
            SchemaProperty(name="city", logicalType="string"),
        ],
    )

    # Act
    result = prop.children()

    # Assert
    actual = [child.name for child in result]
    expected = ["age", "city"]
    assert actual == expected


def test_children_should_be_empty_when_property_is_not_nested():
    # Arrange
    prop = SchemaProperty(name="name", logicalType="string")

    # Act
    result = prop.children()

    # Assert
    actual = result
    expected = []
    assert actual == expected


def test_children_should_go_through_arrays():
    # Arrange
    prop = SchemaProperty(
        name="friends",
        logicalType="array",
        items=SchemaProperty(
            logicalType="object",
            properties=[SchemaProperty(name="name", logicalType="string")],
        ),
    )

    # Act
    result = prop.children()

    # Assert
    actual = [child.name for child in result]
    expected = ["name"]
    assert actual == expected


def test_children_should_go_through_maps():
    # Arrange
    prop = SchemaProperty(
        name="attributes",
        logicalType="map",
        map=Map(
            key=SchemaProperty(logicalType="string"),
            value=SchemaProperty(
                logicalType="object",
                properties=[SchemaProperty(name="color", logicalType="string")],
            ),
        ),
    )

    # Act
    result = prop.children()

    # Assert
    actual = [child.name for child in result]
    expected = ["color"]
    assert actual == expected


def test_child_should_return_child_by_name():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    result = prop.child("age")

    # Assert
    actual = result.logicalType
    expected = "integer"
    assert actual == expected


def test_child_should_match_exact_case():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="age", logicalType="integer"),
            SchemaProperty(name="AGE", logicalType="string"),
        ],
    )

    # Act
    result = prop.child("AGE")

    # Assert
    actual = result.logicalType
    expected = "string"
    assert actual == expected


def test_child_should_return_none_when_child_does_not_exist():
    # Arrange
    prop = SchemaProperty(name="profile", logicalType="object", properties=[])

    # Act
    result = prop.child("age")

    # Assert
    assert result is None


def test_getitem_should_return_property_at_path():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                properties=[SchemaProperty(name="city", logicalType="string")],
            )
        ],
    )

    # Act
    result = prop["address.city"]

    # Assert
    actual = result.name
    expected = "city"
    assert actual == expected


def test_getitem_should_accept_sequence_of_names():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                properties=[SchemaProperty(name="city", logicalType="string")],
            )
        ],
    )

    # Act
    result = prop[["address", "city"]]

    # Assert
    actual = result.name
    expected = "city"
    assert actual == expected


def test_getitem_should_raise_property_not_found_when_path_does_not_exist():
    # Arrange
    prop = SchemaProperty(name="profile", logicalType="object", properties=[])

    # Act / Assert
    with pytest.raises(PropertyNotFoundError, match="Property `address.city` not found."):
        prop["address.city"]


def test_contains_should_pass_when_path_exists():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act / Assert
    assert "age" in prop


def test_contains_should_not_pass_when_path_does_not_exist():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act / Assert
    assert "age.years" not in prop


def test_add_should_append_child():
    # Arrange
    prop = SchemaProperty(name="profile", logicalType="object")

    # Act
    prop.add(SchemaProperty(name="age", logicalType="integer"))

    # Assert
    actual = [child.name for child in prop.children()]
    expected = ["age"]
    assert actual == expected


def test_add_should_return_same_property():
    # Arrange
    prop = SchemaProperty(name="profile", logicalType="object")

    # Act
    result = prop.add(SchemaProperty(name="age", logicalType="integer"))

    # Assert
    assert result is prop


def test_add_should_add_child_to_array_elements():
    # Arrange
    prop = SchemaProperty(
        name="friends", logicalType="array", items=SchemaProperty(logicalType="object")
    )

    # Act
    prop.add(SchemaProperty(name="name", logicalType="string"))

    # Assert
    actual = [child.name for child in prop.items.properties]
    expected = ["name"]
    assert actual == expected


def test_add_should_add_child_to_map_values():
    # Arrange
    prop = SchemaProperty(
        name="attributes",
        logicalType="map",
        map=Map(
            key=SchemaProperty(logicalType="string"), value=SchemaProperty(logicalType="object")
        ),
    )

    # Act
    prop.add(SchemaProperty(name="color", logicalType="string"))

    # Assert
    actual = [child.name for child in prop.map.value.properties]
    expected = ["color"]
    assert actual == expected


def test_add_should_raise_schema_error_when_property_cannot_hold_children():
    # Arrange
    prop = SchemaProperty(name="name", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.add(SchemaProperty(name="first", logicalType="string"))


def test_add_should_add_child_whose_name_differs_only_by_case():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    prop.add(SchemaProperty(name="AGE", logicalType="string"))

    # Assert
    actual = [child.name for child in prop.children()]
    expected = ["age", "AGE"]
    assert actual == expected


def test_add_should_raise_schema_error_when_name_exists():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.add(SchemaProperty(name="age", logicalType="string"))


def test_remove_should_remove_child():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="age", logicalType="integer"),
            SchemaProperty(name="city", logicalType="string"),
        ],
    )

    # Act
    prop.remove("age")

    # Assert
    actual = [child.name for child in prop.children()]
    expected = ["city"]
    assert actual == expected


def test_remove_should_return_same_property():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    result = prop.remove("age")

    # Assert
    assert result is prop


def test_remove_should_match_exact_case():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="age", logicalType="integer"),
            SchemaProperty(name="Age", logicalType="integer"),
        ],
    )

    # Act
    prop.remove("Age")

    # Assert
    actual = [child.name for child in prop.children()]
    expected = ["age"]
    assert actual == expected


def test_remove_should_remove_child_of_array_elements():
    # Arrange
    prop = SchemaProperty(
        name="friends",
        logicalType="array",
        items=SchemaProperty(
            logicalType="object",
            properties=[
                SchemaProperty(name="name", logicalType="string"),
                SchemaProperty(name="email", logicalType="string"),
            ],
        ),
    )

    # Act
    prop.remove("email")

    # Assert
    actual = [child.name for child in prop.items.properties]
    expected = ["name"]
    assert actual == expected


def test_remove_should_raise_property_not_found_when_child_does_not_exist():
    # Arrange
    prop = SchemaProperty(name="profile", logicalType="object", properties=[])

    # Act / Assert
    with pytest.raises(PropertyNotFoundError):
        prop.remove("age")


def test_rename_should_change_name():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    result = prop.rename("years")

    # Assert
    actual = (
        result is prop,
        prop.name,
    )
    expected = (
        True,
        "years",
    )
    assert actual == expected


def test_show_should_print_property_as_yaml(capsys):
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    prop.show()

    # Assert
    actual = capsys.readouterr().out
    expected = (
        "name: profile\nlogicalType: object\nproperties:\n- name: age\n  logicalType: integer\n\n"
    )
    assert actual == expected


def test_show_should_raise_schema_error_when_theme_is_unknown():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act / Assert
    with pytest.raises(SchemaError, match="Invalid value 'draculaa'. Must be one of:"):
        prop.show("draculaa")


def test_clone_should_copy_property():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    result = prop.clone()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "profile",
        "logicalType": "object",
        "properties": [{"name": "age", "logicalType": "integer"}],
    }
    assert actual == expected


def test_clone_should_be_independent_from_original():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[SchemaProperty(name="age", logicalType="integer")],
    )

    # Act
    result = prop.clone()
    result.remove("age")

    # Assert
    actual = list(prop.find_all_fields())
    expected = ["age"]
    assert actual == expected


def test_cast_should_change_logical_type():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    result = prop.cast("string")

    # Assert
    actual = (
        result is prop,
        prop.logicalType,
    )
    expected = (
        True,
        "string",
    )
    assert actual == expected


def test_cast_should_drop_physical_type():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer", physicalType="int")

    # Act
    prop.cast("string")

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {"name": "age", "logicalType": "string"}
    assert actual == expected


def test_cast_should_store_logical_type_value():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    result = prop.cast("string")

    # Assert
    assert result.logicalType is LogicalType.STRING


def test_cast_should_raise_schema_error_when_logical_type_is_unknown():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.cast("varchar")


def test_to_type_should_change_type():
    # Arrange
    prop = SchemaProperty(name="active", logicalType="string")

    # Act
    result = prop.to_type("boolean")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "active", "logicalType": "boolean"}
    assert actual == expected


def test_to_type_should_return_same_property():
    # Arrange
    prop = SchemaProperty(name="active", logicalType="string")

    # Act
    result = prop.to_type("boolean")

    # Assert
    assert result is prop


def test_to_type_should_drop_physical_type():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer", physicalType="int")

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "age", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_type_options():
    # Arrange
    prop = SchemaProperty(name="code", logicalType="string", logicalTypeOptions={"maxLength": 3})

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "code", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_conventions():
    # Arrange
    prop = SchemaProperty(name="hash", logicalType="string", binary=True, typeSize=16)

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "hash", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_nested_properties():
    # Arrange
    prop = SchemaProperty(
        name="address",
        logicalType="object",
        properties=[SchemaProperty(name="city", logicalType="string")],
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "address", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_items():
    # Arrange
    prop = SchemaProperty(
        name="tags",
        logicalType="array",
        items=SchemaProperty(logicalType="string"),
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "tags", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_map():
    # Arrange
    prop = SchemaProperty(
        name="labels",
        logicalType="map",
        map=Map(
            key=SchemaProperty(logicalType="string"), value=SchemaProperty(logicalType="string")
        ),
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "labels", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_vendor_custom_property():
    # Arrange
    prop = SchemaProperty(
        name="email",
        logicalType="string",
        customProperties=[{"property": "avro.java.string", "value": "String", "vendor": "avro"}],
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "email", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_drop_default():
    # Arrange
    prop = SchemaProperty(
        name="score",
        logicalType="integer",
        customProperties=[{"property": "default", "value": 0}],
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "score", "logicalType": "string"}
    assert actual == expected


def test_to_type_should_keep_documentation():
    # Arrange
    prop = SchemaProperty(
        name="id",
        logicalType="string",
        description="User id",
        examples=["42"],
    )

    # Act
    result = prop.to_type("boolean")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "id",
        "logicalType": "boolean",
        "description": "User id",
        "examples": ["42"],
    }
    assert actual == expected


def test_to_type_should_keep_constraints():
    # Arrange
    prop = SchemaProperty(
        name="id",
        logicalType="string",
        required=True,
        unique=True,
        primaryKey=True,
    )

    # Act
    result = prop.to_type("boolean")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "id",
        "logicalType": "boolean",
        "required": True,
        "unique": True,
        "primaryKey": True,
    }
    assert actual == expected


def test_to_type_should_keep_custom_property_without_vendor():
    # Arrange
    prop = SchemaProperty(
        name="id",
        logicalType="integer",
        customProperties=[{"property": "order", "value": "descending"}],
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "id",
        "logicalType": "string",
        "customProperties": [{"property": "order", "value": "descending"}],
    }
    assert actual == expected


def test_to_type_should_keep_type_name_with_namespace():
    # Arrange
    prop = SchemaProperty(
        name="status",
        logicalType="integer",
        typeName="Status",
        namespace="com.acme",
    )

    # Act
    result = prop.to_type("string")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "status",
        "logicalType": "string",
        "customProperties": [
            {"property": "typeName", "value": "Status"},
            {"property": "namespace", "value": "com.acme"},
        ],
    }
    assert actual == expected


def test_to_integer_should_write_i32_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_integer()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "i32"},
    }
    assert actual == expected


def test_to_int128_should_write_i128_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_int128()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "i128"},
    }
    assert actual == expected


def test_to_uint8_should_write_u8_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_uint8()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "u8"},
    }
    assert actual == expected


def test_to_uint16_should_write_u16_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_uint16()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "u16"},
    }
    assert actual == expected


def test_to_uint32_should_write_u32_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_uint32()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "u32"},
    }
    assert actual == expected


def test_to_uint64_should_write_u64_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_uint64()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "u64"},
    }
    assert actual == expected


def test_to_uint128_should_write_u128_format():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_uint128()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": "u128"},
    }
    assert actual == expected


def test_to_number_should_write_f32_format():
    # Arrange
    prop = SchemaProperty(name="score", logicalType="string")

    # Act
    result = prop.to_number()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "score",
        "logicalType": "number",
        "logicalTypeOptions": {"format": "f32"},
    }
    assert actual == expected


def test_to_time_should_write_micros():
    # Arrange
    prop = SchemaProperty(name="opens_at", logicalType="string")

    # Act
    result = prop.to_time()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "opens_at",
        "logicalType": "time",
        "customProperties": [{"property": "timeUnit", "value": "micros"}],
    }
    assert actual == expected


def test_to_timestamp_should_write_micros_with_timezone():
    # Arrange
    prop = SchemaProperty(name="created_at", logicalType="string")

    # Act
    result = prop.to_timestamp()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "created_at",
        "logicalType": "timestamp",
        "logicalTypeOptions": {"timezone": True},
        "customProperties": [{"property": "timeUnit", "value": "micros"}],
    }
    assert actual == expected


def test_to_timestamp_ntz_should_write_micros_without_timezone():
    # Arrange
    prop = SchemaProperty(name="created_at", logicalType="string")

    # Act
    result = prop.to_timestamp_ntz()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "created_at",
        "logicalType": "timestamp",
        "logicalTypeOptions": {"timezone": False},
        "customProperties": [{"property": "timeUnit", "value": "micros"}],
    }
    assert actual == expected


def test_to_decimal_should_default_to_ten_digits_without_scale():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="string")

    # Act
    result = prop.to_decimal()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "price",
        "logicalType": "number",
        "customProperties": [
            {"property": "precision", "value": 10},
            {"property": "scale", "value": 0},
        ],
    }
    assert actual == expected


def test_to_decimal_should_write_given_digits():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="string")

    # Act
    result = prop.to_decimal(precision=12, scale=2)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "price",
        "logicalType": "number",
        "customProperties": [
            {"property": "precision", "value": 12},
            {"property": "scale", "value": 2},
        ],
    }
    assert actual == expected


def test_to_object_should_start_without_properties():
    # Arrange
    prop = SchemaProperty(name="address", logicalType="string")

    # Act
    result = prop.to_object()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {"name": "address", "logicalType": "object", "properties": []}
    assert actual == expected


def test_to_array_should_default_items_to_string():
    # Arrange
    prop = SchemaProperty(name="tags", logicalType="string")

    # Act
    result = prop.to_array()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "tags",
        "logicalType": "array",
        "items": {"logicalType": "string"},
    }
    assert actual == expected


def test_to_array_should_set_items_to_given_type():
    # Arrange
    prop = SchemaProperty(name="scores", logicalType="string")

    # Act
    result = prop.to_array(of="int32")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "scores",
        "logicalType": "array",
        "items": {"logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
    }
    assert actual == expected


def test_to_map_should_default_entries_to_string():
    # Arrange
    prop = SchemaProperty(name="labels", logicalType="string")

    # Act
    result = prop.to_map()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "labels",
        "logicalType": "map",
        "map": {
            "key": {"logicalType": "string"},
            "value": {"logicalType": "string"},
        },
    }
    assert actual == expected


def test_to_map_should_set_keys_to_given_type():
    # Arrange
    prop = SchemaProperty(name="labels", logicalType="string")

    # Act
    result = prop.to_map(key="int32")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "labels",
        "logicalType": "map",
        "map": {
            "key": {"logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
            "value": {"logicalType": "string"},
        },
    }
    assert actual == expected


def test_to_map_should_set_values_to_given_type():
    # Arrange
    prop = SchemaProperty(name="labels", logicalType="string")

    # Act
    result = prop.to_map(value="int32")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "labels",
        "logicalType": "map",
        "map": {
            "key": {"logicalType": "string"},
            "value": {"logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        },
    }
    assert actual == expected


def test_to_vector_should_write_element_type_with_dimensions():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act
    result = prop.to_vector(of="bfloat16", dimensions=1536)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "bfloat16", "dimensions": 1536},
    }
    assert actual == expected


def test_to_vector_should_write_float32_element_type_when_none_is_given():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act
    result = prop.to_vector(dimensions=1536)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "float32", "dimensions": 1536},
    }
    assert actual == expected


def test_to_vector_should_raise_schema_error_when_element_type_is_unknown():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_vector(of="float8", dimensions=1536)


def test_to_vector_should_raise_schema_error_when_dimensions_are_not_given():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_vector(of="bfloat16")


@pytest.mark.parametrize("dimensions", [0, -1])
def test_to_vector_should_raise_schema_error_when_dimensions_are_below_one(dimensions):
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_vector(dimensions=dimensions)


@pytest.mark.parametrize(
    "type_name, format",
    [
        ("int32", "i32"),
        ("int128", "i128"),
        ("uint8", "u8"),
        ("uint16", "u16"),
        ("uint32", "u32"),
        ("uint64", "u64"),
        ("uint128", "u128"),
    ],
)
def test_to_type_should_accept_tiozin_logical_type(type_name, format):
    # Arrange
    prop = SchemaProperty(name="age", logicalType="string")

    # Act
    result = prop.to_type(type_name)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "age",
        "logicalType": "integer",
        "logicalTypeOptions": {"format": format},
    }
    assert actual == expected


def test_to_type_should_turn_number_into_decimal_when_precision_is_given():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="string")

    # Act
    result = prop.to_type("number", precision=12)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "price",
        "logicalType": "number",
        "customProperties": [
            {"property": "precision", "value": 12},
            {"property": "scale", "value": 0},
        ],
    }
    assert actual == expected


def test_to_type_should_turn_number_into_decimal_when_scale_is_given():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="string")

    # Act
    result = prop.to_type("number", scale=2)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "price",
        "logicalType": "number",
        "customProperties": [
            {"property": "precision", "value": 10},
            {"property": "scale", "value": 2},
        ],
    }
    assert actual == expected


def test_to_type_should_turn_varchar_into_unbounded_string_when_length_is_not_given():
    # Arrange
    prop = SchemaProperty(name="code", logicalType="integer")

    # Act
    result = prop.to_type("varchar")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "code",
        "logicalType": "string",
    }
    assert actual == expected


def test_to_type_should_pass_length_to_varchar():
    # Arrange
    prop = SchemaProperty(name="code", logicalType="integer")

    # Act
    result = prop.to_type("varchar", length=3)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "code",
        "logicalType": "string",
        "logicalTypeOptions": {"maxLength": 3},
    }
    assert actual == expected


def test_to_type_should_write_char_of_length_one():
    # Arrange
    prop = SchemaProperty(name="grade", logicalType="integer")

    # Act
    result = prop.to_type("char")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "grade",
        "logicalType": "string",
        "logicalTypeOptions": {"minLength": 1, "maxLength": 1},
    }
    assert actual == expected


def test_to_type_should_pass_size_to_fixed():
    # Arrange
    prop = SchemaProperty(name="hash", logicalType="integer")

    # Act
    result = prop.to_type("fixed", size=16)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "hash",
        "logicalType": "string",
        "customProperties": [
            {"property": "binary", "value": True},
            {"property": "typeSize", "value": 16},
        ],
    }
    assert actual == expected


def test_to_type_should_pass_time_unit_to_timestamp_ntz():
    # Arrange
    prop = SchemaProperty(name="created_at", logicalType="string")

    # Act
    result = prop.to_type("timestamp_ntz", time_unit="millis")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "created_at",
        "logicalType": "timestamp",
        "logicalTypeOptions": {"timezone": False},
        "customProperties": [{"property": "timeUnit", "value": "millis"}],
    }
    assert actual == expected


def test_to_type_should_pass_time_unit_to_time():
    # Arrange
    prop = SchemaProperty(name="opens_at", logicalType="string")

    # Act
    result = prop.to_type("time", time_unit="nanos")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "opens_at",
        "logicalType": "time",
        "customProperties": [{"property": "timeUnit", "value": "nanos"}],
    }
    assert actual == expected


def test_to_type_should_pass_element_type_to_vector():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act
    result = prop.to_type("vector", of="bfloat16", dimensions=3)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "bfloat16", "dimensions": 3},
    }
    assert actual == expected


def test_to_type_should_pass_dimensions_to_vector():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act
    result = prop.to_type("vector", dimensions=3)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "embedding",
        "logicalType": "vector",
        "logicalTypeOptions": {"elementType": "float32", "dimensions": 3},
    }
    assert actual == expected


def test_to_type_should_raise_schema_error_when_type_is_unknown():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_type("text")


def test_to_type_should_raise_schema_error_when_fixed_has_no_size():
    # Arrange
    prop = SchemaProperty(name="hash", logicalType="integer")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_type("fixed")


def test_to_type_should_raise_schema_error_when_vector_has_no_dimensions():
    # Arrange
    prop = SchemaProperty(name="embedding", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_type("vector")


def test_to_type_should_raise_type_error_when_argument_does_not_apply():
    # Arrange
    prop = SchemaProperty(name="x")

    # Act / Assert
    with pytest.raises(TypeError):
        prop.to_type("int32", length=5)


def test_to_type_should_raise_type_error_when_char_has_length():
    # Arrange
    prop = SchemaProperty(name="grade", logicalType="integer")

    # Act / Assert
    with pytest.raises(TypeError):
        prop.to_type("char", length=2)


def test_to_type_should_raise_schema_error_when_precision_is_zero():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_type("decimal", precision=0)


@pytest.mark.parametrize(
    "type, arguments",
    [
        ("number", {"precision": 0}),
        ("decimal", {"scale": -1}),
        ("number", {"scale": -1}),
        ("fixed", {"size": 0}),
        ("varchar", {"length": 0}),
        ("array", {"of": "bad"}),
        ("map", {"key": "bad"}),
        ("map", {"value": "bad"}),
        ("time", {"time_unit": "bad"}),
        ("timestamp", {"time_unit": "bad"}),
        ("timestamp_ntz", {"time_unit": "bad"}),
        ("vector", {"of": "bad", "dimensions": 3}),
        ("vector", {"dimensions": 0}),
    ],
)
def test_to_type_should_raise_schema_error_when_argument_is_invalid(type, arguments):
    # Arrange
    prop = SchemaProperty(name="code", logicalType="string")

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.to_type(type, **arguments)


@pytest.mark.parametrize(
    "type, arguments",
    [
        ("fixed", {}),
        ("vector", {}),
        ("decimal", {"precision": 0}),
        ("number", {"precision": 0}),
        ("decimal", {"scale": -1}),
        ("number", {"scale": -1}),
        ("fixed", {"size": 0}),
        ("varchar", {"length": 0}),
        ("array", {"of": "bad"}),
        ("map", {"key": "bad"}),
        ("map", {"value": "bad"}),
        ("time", {"time_unit": "bad"}),
        ("timestamp", {"time_unit": "bad"}),
        ("timestamp_ntz", {"time_unit": "bad"}),
        ("vector", {"of": "bad", "dimensions": 3}),
        ("vector", {"dimensions": 0}),
    ],
)
def test_to_type_should_leave_property_unchanged_when_argument_is_invalid(type, arguments):
    # Arrange
    prop = SchemaProperty(
        name="code",
        description="Customer code",
        logicalType="string",
        logicalTypeOptions={"maxLength": 3},
    )

    # Act
    with pytest.raises(SchemaError):
        prop.to_type(type, **arguments)

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {
        "name": "code",
        "description": "Customer code",
        "logicalType": "string",
        "logicalTypeOptions": {"maxLength": 3},
    }
    assert actual == expected


@pytest.mark.parametrize(
    "builder, expected",
    [
        (SchemaProperty.of_string, {"logicalType": "string"}),
        (SchemaProperty.of_integer, {"logicalType": "integer"}),
        (SchemaProperty.of_number, {"logicalType": "number"}),
        (SchemaProperty.of_boolean, {"logicalType": "boolean"}),
        (SchemaProperty.of_date, {"logicalType": "date"}),
        (SchemaProperty.of_timestamp, {"logicalType": "timestamp"}),
        (SchemaProperty.of_time, {"logicalType": "time"}),
        (SchemaProperty.of_object, {"logicalType": "object"}),
        (
            SchemaProperty.of_time_millis,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "millis"}],
            },
        ),
        (
            SchemaProperty.of_time_micros,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "micros"}],
            },
        ),
        (
            SchemaProperty.of_time_nanos,
            {
                "logicalType": "time",
                "customProperties": [{"property": "timeUnit", "value": "nanos"}],
            },
        ),
        (
            SchemaProperty.of_timestamp_millis,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "millis"}],
            },
        ),
        (
            SchemaProperty.of_timestamp_micros,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "micros"}],
            },
        ),
        (
            SchemaProperty.of_timestamp_nanos,
            {
                "logicalType": "timestamp",
                "customProperties": [{"property": "timeUnit", "value": "nanos"}],
            },
        ),
        (
            SchemaProperty.of_timestamp_ntz,
            {"logicalType": "timestamp", "logicalTypeOptions": {"timezone": False}},
        ),
        (
            SchemaProperty.of_int8,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "i8"}},
        ),
        (
            SchemaProperty.of_int16,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "i16"}},
        ),
        (
            SchemaProperty.of_int32,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "i32"}},
        ),
        (
            SchemaProperty.of_int64,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "i64"}},
        ),
        (
            SchemaProperty.of_int128,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "i128"}},
        ),
        (
            SchemaProperty.of_uint8,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "u8"}},
        ),
        (
            SchemaProperty.of_uint16,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "u16"}},
        ),
        (
            SchemaProperty.of_uint32,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "u32"}},
        ),
        (
            SchemaProperty.of_uint64,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "u64"}},
        ),
        (
            SchemaProperty.of_uint128,
            {"logicalType": "integer", "logicalTypeOptions": {"format": "u128"}},
        ),
        (
            SchemaProperty.of_float32,
            {"logicalType": "number", "logicalTypeOptions": {"format": "f32"}},
        ),
        (
            SchemaProperty.of_float64,
            {"logicalType": "number", "logicalTypeOptions": {"format": "f64"}},
        ),
        (
            SchemaProperty.of_uuid,
            {"logicalType": "string", "logicalTypeOptions": {"format": "uuid"}},
        ),
        (SchemaProperty.of_varchar, {"logicalType": "string"}),
        (
            SchemaProperty.of_char,
            {"logicalType": "string", "logicalTypeOptions": {"minLength": 1, "maxLength": 1}},
        ),
        (
            SchemaProperty.of_binary,
            {"logicalType": "string", "customProperties": [{"property": "binary", "value": True}]},
        ),
    ],
)
def test_of_type_should_build_property_of_its_type(builder, expected):
    # Act
    result = builder()

    # Assert
    actual = result.model_dump(mode="json", exclude_unset=True)
    assert actual == expected


def test_of_type_should_set_attributes():
    # Act
    result = SchemaProperty.of_decimal(10, 2, description="Order price")

    # Assert
    actual = result.model_dump(mode="json", exclude_unset=True)
    expected = {
        "logicalType": "number",
        "description": "Order price",
        "customProperties": [
            {"property": "precision", "value": 10},
            {"property": "scale", "value": 2},
        ],
    }
    assert actual == expected


def test_with_options_should_prefer_options_over_logical_type_options_over_current_options():
    # Arrange
    prop = SchemaProperty(
        logicalType="integer",
        logicalTypeOptions={"format": "i32", "minimum": 0, "maximum": 10, "multipleOf": 1},
    )
    options = IntegerOptions(maximum=20, multipleOf=2)

    # Act
    result = prop.with_options(options, multipleOf=5)

    # Assert
    actual = result.logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    expected = {"format": "i32", "minimum": 0, "maximum": 20, "multipleOf": 5}
    assert actual == expected


def test_with_options_should_ignore_options_given_as_none():
    # Arrange
    prop = SchemaProperty(logicalType="integer", logicalTypeOptions={"minimum": 0})

    # Act
    prop.with_options({"maximum": 20}, minimum=None)

    # Assert
    actual = prop.logicalTypeOptions.model_dump(mode="json", exclude_unset=True)
    expected = {"minimum": 0, "maximum": 20}
    assert actual == expected


def test_with_options_should_leave_property_unchanged_when_no_option_is_given():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    prop.with_options(None, minimum=None)

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {"name": "age", "logicalType": "integer"}
    assert actual == expected


def test_require_should_mark_property_as_required():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer")

    # Act
    result = prop.require()

    # Assert
    actual = (
        result is prop,
        prop.required,
    )
    expected = (
        True,
        True,
    )
    assert actual == expected


def test_optional_should_mark_property_as_optional():
    # Arrange
    prop = SchemaProperty(name="age", logicalType="integer", required=True)

    # Act
    result = prop.optional()

    # Assert
    actual = (
        result is prop,
        prop.required,
    )
    expected = (
        True,
        False,
    )
    assert actual == expected


def test_optional_should_raise_schema_error_when_property_is_primary_key():
    # Arrange
    prop = SchemaProperty(name="id", logicalType="integer", primaryKey=True)

    # Act / Assert
    with pytest.raises(SchemaError, match="Primary key `id` cannot be optional"):
        prop.optional()


def test_copy_without_constraints_should_mark_property_as_optional():
    # Arrange
    prop = SchemaProperty(name="email", logicalType="string", required=True)

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "email",
        "logicalType": "string",
        "required": False,
    }
    assert actual == expected


def test_copy_without_constraints_should_drop_constraints():
    # Arrange
    prop = SchemaProperty(
        name="id",
        logicalType="integer",
        required=True,
        primaryKey=True,
        primaryKeyPosition=1,
        unique=True,
        partitioned=True,
        partitionKeyPosition=1,
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "id",
        "logicalType": "integer",
        "required": False,
    }
    assert actual == expected


def test_copy_without_constraints_should_keep_other_attributes():
    # Arrange
    prop = SchemaProperty(
        name="email",
        logicalType="string",
        logicalTypeOptions={"maxLength": 120},
        description="Contact email",
        tags=["contact"],
        required=True,
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "email",
        "logicalType": "string",
        "logicalTypeOptions": {"maxLength": 120},
        "description": "Contact email",
        "tags": ["contact"],
        "required": False,
    }
    assert actual == expected


def test_copy_without_constraints_should_leave_original_unchanged():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        required=True,
        properties=[
            SchemaProperty(name="id", logicalType="integer", required=True, primaryKey=True),
        ],
    )

    # Act
    prop.copy_without_constraints()

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {
        "name": "profile",
        "logicalType": "object",
        "required": True,
        "properties": [
            {"name": "id", "logicalType": "integer", "required": True, "primaryKey": True},
        ],
    }
    assert actual == expected


def test_copy_without_constraints_should_return_new_property():
    # Arrange
    prop = SchemaProperty(name="email", logicalType="string", required=True)

    # Act
    result = prop.copy_without_constraints()

    # Assert
    assert result is not prop


def test_copy_without_constraints_should_relax_object_children():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="id", logicalType="integer", required=True, primaryKey=True),
        ],
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "profile",
        "logicalType": "object",
        "required": False,
        "properties": [
            {"name": "id", "logicalType": "integer", "required": False},
        ],
    }
    assert actual == expected


def test_copy_without_constraints_should_relax_children_of_array_of_objects():
    # Arrange
    prop = SchemaProperty(
        name="friends",
        logicalType="array",
        items=SchemaProperty(
            logicalType="object",
            properties=[
                SchemaProperty(name="id", logicalType="integer", required=True, unique=True),
            ],
        ),
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "friends",
        "logicalType": "array",
        "required": False,
        "items": {
            "logicalType": "object",
            "properties": [
                {"name": "id", "logicalType": "integer", "required": False},
            ],
        },
    }
    assert actual == expected


def test_copy_without_constraints_should_relax_children_of_map_of_objects():
    # Arrange
    prop = SchemaProperty(
        name="attributes",
        logicalType="map",
        map=Map(
            key=SchemaProperty(logicalType="string"),
            value=SchemaProperty(
                logicalType="object",
                properties=[
                    SchemaProperty(
                        name="color",
                        logicalType="string",
                        required=True,
                        partitioned=True,
                    ),
                ],
            ),
        ),
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "attributes",
        "logicalType": "map",
        "required": False,
        "map": {
            "key": {"logicalType": "string"},
            "value": {
                "logicalType": "object",
                "properties": [
                    {"name": "color", "logicalType": "string", "required": False},
                ],
            },
        },
    }
    assert actual == expected


def test_copy_without_constraints_should_relax_deeply_nested_descendants():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                required=True,
                properties=[
                    SchemaProperty(
                        name="zip",
                        logicalType="string",
                        required=True,
                        primaryKey=True,
                        primaryKeyPosition=1,
                    ),
                ],
            ),
        ],
    )

    # Act
    result = prop.copy_without_constraints()

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "profile",
        "logicalType": "object",
        "required": False,
        "properties": [
            {
                "name": "address",
                "logicalType": "object",
                "required": False,
                "properties": [
                    {"name": "zip", "logicalType": "string", "required": False},
                ],
            },
        ],
    }
    assert actual == expected


def test_find_all_fields_should_return_descendants_by_path():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                properties=[SchemaProperty(name="city", logicalType="string")],
            ),
            SchemaProperty(name="age", logicalType="integer"),
        ],
    )

    # Act
    result = prop.find_all_fields()

    # Assert
    actual = list(result)
    expected = ["address", "address.city", "age"]
    assert actual == expected


def test_find_all_fields_should_go_through_arrays():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="friends",
                logicalType="array",
                items=SchemaProperty(
                    logicalType="object",
                    properties=[SchemaProperty(name="name", logicalType="string")],
                ),
            ),
        ],
    )

    # Act
    result = prop.find_all_fields()

    # Assert
    actual = list(result)
    expected = ["friends", "friends.name"]
    assert actual == expected


def test_find_all_fields_should_go_through_maps():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="attributes",
                logicalType="map",
                map=Map(
                    key=SchemaProperty(logicalType="string"),
                    value=SchemaProperty(
                        logicalType="object",
                        properties=[SchemaProperty(name="color", logicalType="string")],
                    ),
                ),
            ),
        ],
    )

    # Act
    result = prop.find_all_fields()

    # Assert
    actual = list(result)
    expected = ["attributes", "attributes.color"]
    assert actual == expected


def test_flatten_should_return_descendants_with_deprecation_warning():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                properties=[SchemaProperty(name="city", logicalType="string")],
            ),
            SchemaProperty(name="age", logicalType="integer"),
        ],
    )

    # Act
    with pytest.warns(DeprecationWarning, match=r"Use `find_all_fields\(\)` instead"):
        result = prop.flatten()

    # Assert
    actual = list(result)
    expected = ["address", "address.city", "age"]
    assert actual == expected


def test_find_should_return_properties_matching_glob():
    # Arrange
    prop = SchemaProperty(
        name="events",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="payload",
                logicalType="object",
                properties=[
                    SchemaProperty(name="name", logicalType="string"),
                    SchemaProperty(name="first_name", logicalType="string"),
                    SchemaProperty(name="last_name", logicalType="string"),
                ],
            ),
        ],
    )

    # Act
    result = prop.find("payload.*_name")

    # Assert
    actual = list(result)
    expected = ["payload.first_name", "payload.last_name"]
    assert actual == expected


def test_find_should_return_properties_recursively_when_glob_is_omitted():
    # Arrange
    prop = SchemaProperty(
        name="events",
        logicalType="object",
        properties=[
            SchemaProperty(name="id", logicalType="integer"),
            SchemaProperty(
                name="payload",
                logicalType="object",
                properties=[
                    SchemaProperty(
                        name="address",
                        logicalType="object",
                        properties=[
                            SchemaProperty(name="city", logicalType="string"),
                        ],
                    ),
                ],
            ),
        ],
    )

    # Act
    result = prop.find()

    # Assert
    actual = list(result)
    expected = ["id", "payload", "payload.address", "payload.address.city"]
    assert actual == expected


def test_find_should_match_exact_case():
    # Arrange
    prop = SchemaProperty(
        name="events",
        logicalType="object",
        properties=[
            SchemaProperty(name="email", logicalType="string"),
            SchemaProperty(name="EMAIL_ADDRESS", logicalType="string"),
        ],
    )

    # Act
    result = prop.find("email*")

    # Assert
    actual = list(result)
    expected = ["email"]
    assert actual == expected


def test_find_should_ignore_case_when_case_sensitive_is_false():
    # Arrange
    prop = SchemaProperty(
        name="events",
        logicalType="object",
        properties=[
            SchemaProperty(name="email", logicalType="string"),
            SchemaProperty(name="EMAIL_ADDRESS", logicalType="string"),
        ],
    )

    # Act
    result = prop.find("email*", case_sensitive=False)

    # Assert
    actual = list(result)
    expected = ["email", "EMAIL_ADDRESS"]
    assert actual == expected


def test_find_should_return_the_schema_properties_instead_of_copies():
    # Arrange
    prop = SchemaProperty(
        name="events",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="payload",
                logicalType="object",
                properties=[
                    SchemaProperty(name="first_name", logicalType="string"),
                    SchemaProperty(name="age", logicalType="string"),
                ],
            ),
        ],
    )

    # Act
    prop.find("payload.*_name").require()

    # Assert
    actual = list(prop.find_required_fields())
    expected = ["payload.first_name"]
    assert actual == expected


def test_find_sensitive_candidates_should_return_sensitive_descendants():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(name="Password", logicalType="string"),
            SchemaProperty(name="card_number", logicalType="string"),
            SchemaProperty(name="bio", logicalType="string"),
        ],
    )

    # Act
    result = prop.find_sensitive_candidates()

    # Assert
    actual = list(result)
    expected = ["Password", "card_number"]
    assert actual == expected


def test_find_pii_candidates_should_return_pii_descendants():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(name="customerEmail", logicalType="string"),
            SchemaProperty(name="cpf", logicalType="string"),
            SchemaProperty(name="bio", logicalType="string"),
        ],
    )

    # Act
    result = prop.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["customerEmail", "cpf"]
    assert actual == expected


def test_find_pii_candidates_should_find_nested_descendants_by_full_path():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="address",
                logicalType="object",
                properties=[SchemaProperty(name="zip_code", logicalType="string")],
            ),
        ],
    )

    # Act
    result = prop.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["address.zip_code"]
    assert actual == expected


def test_find_pii_candidates_should_skip_descendants_matching_sensitive_terms():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(name="email_password", logicalType="string"),
            SchemaProperty(name="customerEmail", logicalType="string"),
        ],
    )

    # Act
    result = prop.find_pii_candidates()

    # Assert
    actual = list(result)
    expected = ["customerEmail"]
    assert actual == expected


def test_find_sensitive_candidates_should_add_given_terms():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(name="nr_matricula", logicalType="string"),
            SchemaProperty(name="bio", logicalType="string"),
        ],
    )

    # Act
    result = prop.find_sensitive_candidates(terms="matricula")

    # Assert
    actual = list(result)
    expected = ["nr_matricula"]
    assert actual == expected


def test_auto_classify_should_classify_descendants_by_level():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[
            SchemaProperty(name="Password", logicalType="string"),
            SchemaProperty(name="cpf", logicalType="string"),
            SchemaProperty(name="bio", logicalType="string"),
        ],
    )

    # Act
    prop.auto_classify()

    # Assert
    actual = {path: field.classification for path, field in prop.find_all_fields().items()}
    expected = {
        "Password": "sensitive",
        "cpf": "pii",
        "bio": None,
    }
    assert actual == expected


def test_auto_classify_should_return_same_property():
    # Arrange
    prop = SchemaProperty(
        name="user",
        logicalType="object",
        properties=[SchemaProperty(name="cpf", logicalType="string")],
    )

    # Act
    result = prop.auto_classify()

    # Assert
    assert result is prop


def test_sort_should_sort_children_by_name_at_every_level():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="name", logicalType="string"),
            SchemaProperty(
                name="Address",
                logicalType="object",
                properties=[
                    SchemaProperty(name="zip", logicalType="string"),
                    SchemaProperty(name="City", logicalType="string"),
                ],
            ),
        ],
    )

    # Act
    result = prop.sort()

    # Assert
    actual = (
        result is prop,
        list(prop.find_all_fields()),
    )
    expected = (
        True,
        ["Address", "Address.City", "Address.zip", "name"],
    )
    assert actual == expected


def test_normalize_field_names_should_rename_descendants_to_case():
    # Arrange
    prop = SchemaProperty(
        name="Profile",
        logicalType="object",
        properties=[
            SchemaProperty(
                name="HomeAddress",
                logicalType="object",
                properties=[SchemaProperty(name="ZipCode", logicalType="string")],
            )
        ],
    )

    # Act
    result = prop.normalize_field_names(Case.SNAKE)

    # Assert
    actual = (
        result is prop,
        prop.name,
        list(prop.find_all_fields()),
    )
    expected = (
        True,
        "Profile",
        ["home_address", "home_address.zip_code"],
    )
    assert actual == expected


def test_normalize_field_names_should_raise_schema_error_when_siblings_collide():
    # Arrange
    prop = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="FirstName", logicalType="string"),
            SchemaProperty(name="first_name", logicalType="string"),
        ],
    )

    # Act / Assert
    with pytest.raises(SchemaError):
        prop.normalize_field_names(Case.SNAKE)


def test_has_unique_names_should_return_properties_when_names_are_unique():
    # Arrange
    properties = [
        SchemaProperty(name="age", logicalType="integer"),
        SchemaProperty(name="city", logicalType="string"),
    ]

    # Act
    result = SchemaProperty.has_unique_names(properties)

    # Assert
    assert result is properties


def test_has_unique_names_should_raise_schema_error_when_a_property_has_no_name():
    # Arrange
    properties = [SchemaProperty(logicalType="string")]

    # Act / Assert
    with pytest.raises(SchemaError):
        SchemaProperty.has_unique_names(properties)


def test_property_should_default_to_spec_values():
    # Act
    result = SchemaProperty(name="id")

    # Assert
    actual = (
        result.required,
        result.unique,
        result.partitioned,
        result.criticalDataElement,
        result.deprecated,
        result.primaryKeyPosition,
        result.partitionKeyPosition,
        result.semanticType,
        result.primaryKey,
    )
    expected = (
        False,
        False,
        False,
        False,
        False,
        -1,
        -1,
        "column",
        None,
    )
    assert actual == expected


def test_property_should_write_semantic_type_member_as_text():
    # Act
    result = SchemaProperty(name="amount", semanticType=SemanticType.MEASURE)

    # Assert
    actual = result.to_yaml()
    expected = "name: amount\nsemanticType: measure\n"
    assert actual == expected


@pytest.mark.parametrize(
    "logical_type, options_type",
    [
        ("string", StringOptions),
        ("date", DateOptions),
        ("timestamp", TimestampOptions),
        ("time", TimestampOptions),
        ("integer", IntegerOptions),
        ("number", NumberOptions),
        ("object", ObjectOptions),
        ("array", ArrayOptions),
        ("vector", VectorOptions),
    ],
)
def test_property_should_read_options_of_its_logical_type(logical_type, options_type):
    # Act
    result = SchemaProperty(name="value", logicalType=logical_type, logicalTypeOptions={})

    # Assert
    assert type(result.logicalTypeOptions) is options_type


@pytest.mark.parametrize("logical_type", ["boolean", None])
def test_property_should_accept_any_option_when_logical_type_has_no_options(logical_type):
    # Act
    result = SchemaProperty(
        name="value",
        logicalType=logical_type,
        logicalTypeOptions={"precision": 3},
    )

    # Assert
    actual = result.logicalTypeOptions.model_dump()
    expected = {"precision": 3}
    assert actual == expected


def test_property_should_accept_any_option_when_logical_type_is_map():
    # Arrange
    definition = Map(
        key=SchemaProperty(logicalType="string"),
        value=SchemaProperty(logicalType="integer"),
    )

    # Act
    result = SchemaProperty(
        name="value",
        logicalType="map",
        map=definition,
        logicalTypeOptions={"precision": 3},
    )

    # Assert
    actual = result.logicalTypeOptions.model_dump()
    expected = {"precision": 3}
    assert actual == expected


@pytest.mark.parametrize(
    "attributes, expected",
    [
        (
            {"logicalType": "object", "typeName": "Address"},
            [{"property": "typeName", "value": "Address"}],
        ),
        (
            {"logicalType": "object", "namespace": "com.acme"},
            [{"property": "namespace", "value": "com.acme"}],
        ),
        ({"logicalType": "string", "binary": True}, [{"property": "binary", "value": True}]),
        ({"logicalType": "number", "precision": 10}, [{"property": "precision", "value": 10}]),
        ({"logicalType": "number", "scale": 2}, [{"property": "scale", "value": 2}]),
        ({"logicalType": "string", "typeSize": 16}, [{"property": "typeSize", "value": 16}]),
        (
            {"logicalType": "timestamp", "timeUnit": "millis"},
            [{"property": "timeUnit", "value": "millis"}],
        ),
    ],
    ids=["typeName", "namespace", "binary", "precision", "scale", "typeSize", "timeUnit"],
)
def test_model_dump_should_write_convention_field_as_custom_property(attributes, expected):
    # Arrange
    prop = SchemaProperty(name="field", **attributes)

    # Act
    result = prop.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result["customProperties"]
    assert actual == expected


def test_model_dump_should_write_convention_fields_first_in_their_order():
    # Arrange
    prop = SchemaProperty(
        name="price",
        logicalType="number",
        scale=2,
        precision=10,
        customProperties=[{"property": "pii", "value": True}],
    )

    # Act
    result = prop.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result["customProperties"]
    expected = [
        {"property": "precision", "value": 10},
        {"property": "scale", "value": 2},
        {"property": "pii", "value": True},
    ]
    assert actual == expected


def test_model_dump_should_not_write_convention_fields_that_are_not_set():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="number")

    # Act
    result = prop.model_dump(mode="json", exclude_unset=True)

    # Assert
    actual = result
    expected = {"name": "price", "logicalType": "number"}
    assert actual == expected


def test_model_dump_should_not_write_convention_fields_when_custom_properties_are_excluded():
    # Arrange
    prop = SchemaProperty(name="price", logicalType="number", precision=10)

    # Act
    result = prop.model_dump(mode="json", exclude_unset=True, exclude={"customProperties"})

    # Assert
    actual = result
    expected = {"name": "price", "logicalType": "number"}
    assert actual == expected


def test_property_should_take_convention_field_from_custom_property():
    # Act
    result = SchemaProperty(
        name="price",
        logicalType="number",
        customProperties=[{"property": "precision", "value": 10}],
    )

    # Assert
    actual = (
        result.precision,
        result.customProperties,
    )
    expected = (
        10,
        None,
    )
    assert actual == expected


def test_property_should_read_back_convention_field_it_wrote():
    # Arrange
    written = SchemaProperty(
        name="at",
        logicalType="timestamp",
        timeUnit="millis",
    ).model_dump(mode="json", exclude_unset=True)

    # Act
    result = SchemaProperty.model_validate(written)

    # Assert
    actual = result.timeUnit
    expected = "millis"
    assert actual == expected


@pytest.mark.parametrize(
    "custom_property",
    [
        {"property": "precision", "value": 10, "vendor": "avro"},
        {"property": "precision", "value": 10, "description": "Digits"},
        {"property": "precision", "value": 10, "id": "precision_id"},
    ],
    ids=["vendor", "description", "id"],
)
def test_property_should_keep_custom_property_with_more_than_name_and_value(custom_property):
    # Act
    result = SchemaProperty(name="price", logicalType="number", customProperties=[custom_property])

    # Assert
    actual = (
        result.precision,
        result.model_dump(mode="json", exclude_unset=True)["customProperties"],
    )
    expected = (
        None,
        [custom_property],
    )
    assert actual == expected


def test_property_should_prefer_convention_field_over_custom_property():
    # Act
    result = SchemaProperty(
        name="price",
        logicalType="number",
        precision=12,
        customProperties=[{"property": "precision", "value": 10}],
    )

    # Assert
    actual = result.precision
    expected = 12
    assert actual == expected


def test_property_should_raise_model_error_when_logical_type_is_unknown():
    # Act / Assert
    with pytest.raises(ModelError):
        SchemaProperty(name="code", logicalType="varchar")


def test_property_should_raise_model_error_when_option_belongs_to_another_type():
    # Act / Assert
    with pytest.raises(ModelError):
        SchemaProperty(name="code", logicalType="string", logicalTypeOptions={"minimum": 1})


def test_property_should_raise_schema_error_when_relationship_has_from():
    # Act / Assert
    with pytest.raises(SchemaError, match="A property relationship cannot have `from`"):
        SchemaProperty(
            name="customer_id",
            logicalType="integer",
            relationships=[{"from": "orders.customer_id", "to": "customers.id"}],
        )


def test_property_should_default_array_to_string_items():
    # Act
    result = SchemaProperty(name="tags", logicalType="array")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "tags",
        "logicalType": "array",
        "items": {"logicalType": "string"},
    }
    assert actual == expected


def test_property_should_default_array_to_string_items_when_array_type_is_assigned():
    # Arrange
    prop = SchemaProperty(name="tags", logicalType="string")

    # Act
    prop.logicalType = "array"

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {
        "name": "tags",
        "logicalType": "array",
        "items": {"logicalType": "string"},
    }
    assert actual == expected


def test_property_should_default_map_to_string_entries():
    # Act
    result = SchemaProperty(name="scores", logicalType="map")

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "name": "scores",
        "logicalType": "map",
        "map": {
            "key": {"logicalType": "string"},
            "value": {"logicalType": "string"},
        },
    }
    assert actual == expected


def test_property_should_default_map_to_string_entries_when_map_type_is_assigned():
    # Arrange
    prop = SchemaProperty(name="scores", logicalType="object")

    # Act
    prop.logicalType = "map"

    # Assert
    actual = prop.model_dump(exclude_unset=True)
    expected = {
        "name": "scores",
        "logicalType": "map",
        "map": {
            "key": {"logicalType": "string"},
            "value": {"logicalType": "string"},
        },
    }
    assert actual == expected


def test_property_should_accept_children_whose_names_differ_only_by_case():
    # Act
    result = SchemaProperty(
        name="profile",
        logicalType="object",
        properties=[
            SchemaProperty(name="age", logicalType="integer"),
            SchemaProperty(name="Age", logicalType="integer"),
        ],
    )

    # Assert
    actual = [child.name for child in result.children()]
    expected = ["age", "Age"]
    assert actual == expected


def test_property_should_raise_schema_error_when_built_with_duplicate_children():
    # Act / Assert
    with pytest.raises(SchemaError):
        SchemaProperty(
            name="profile",
            logicalType="object",
            properties=[
                SchemaProperty(name="age", logicalType="integer"),
                SchemaProperty(name="age", logicalType="integer"),
            ],
        )


@pytest.mark.parametrize(
    "attributes",
    [
        {"logicalType": "number", "precision": 0},
        {"logicalType": "number", "scale": -1},
        {"logicalType": "string", "typeSize": 0},
        {"logicalType": "timestamp", "timeUnit": "seconds"},
    ],
    ids=["precision", "scale", "typeSize", "timeUnit"],
)
def test_property_should_raise_model_error_when_convention_field_is_invalid(attributes):
    # Act / Assert
    with pytest.raises(ModelError):
        SchemaProperty(name="field", **attributes)

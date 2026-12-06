import pytest

from tiozin import Schema
from tiozin.exceptions import SchemaError


def test_describe_should_describe_every_property_in_schema():
    # Arrange
    schema = Schema(name="users").integer("id").string("email", description="E-mail")
    properties = schema.find_all_fields()

    # Act
    properties.describe("TODO")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "description": "TODO"},
            {"name": "email", "logicalType": "string", "description": "TODO"},
        ],
    }
    assert actual == expected


def test_describe_should_describe_nested_properties():
    # Arrange
    schema = Schema(name="users").object("profile").integer("profile.age")
    properties = schema.find_all_fields()

    # Act
    properties.describe("TODO")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "profile",
                "logicalType": "object",
                "description": "TODO",
                "properties": [
                    {"name": "age", "logicalType": "integer", "description": "TODO"},
                ],
            },
        ],
    }
    assert actual == expected


def test_describe_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.describe("TODO")

    # Assert
    assert result is properties


def test_classify_should_classify_every_property_in_schema():
    # Arrange
    schema = Schema(name="users").integer("id").string("email", classification="pii")
    properties = schema.find_all_fields()

    # Act
    properties.classify("restricted")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "classification": "restricted"},
            {"name": "email", "logicalType": "string", "classification": "restricted"},
        ],
    }
    assert actual == expected


def test_classify_should_classify_nested_properties():
    # Arrange
    schema = Schema(name="users").object("profile").string("profile.email")
    properties = schema.find_all_fields()

    # Act
    properties.classify("pii")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "profile",
                "logicalType": "object",
                "classification": "pii",
                "properties": [
                    {"name": "email", "logicalType": "string", "classification": "pii"},
                ],
            },
        ],
    }
    assert actual == expected


def test_classify_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.classify("pii")

    # Assert
    assert result is properties


def test_set_tags_should_tag_every_property_in_schema():
    # Arrange
    schema = Schema(name="users").integer("id").string("email", tags=["contact"])
    properties = schema.find_all_fields()

    # Act
    properties.set_tags(["gdpr"])

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "tags": ["gdpr"]},
            {"name": "email", "logicalType": "string", "tags": ["gdpr"]},
        ],
    }
    assert actual == expected


def test_set_tags_should_accept_single_tag():
    # Arrange
    properties = Schema(name="users").string("email", tags=["contact"]).find_all_fields()

    # Act
    properties.set_tags("gdpr")

    # Assert
    actual = properties["email"].tags
    expected = ["gdpr"]
    assert actual == expected


def test_set_tags_should_tag_nested_properties():
    # Arrange
    schema = Schema(name="users").object("profile").string("profile.email")
    properties = schema.find_all_fields()

    # Act
    properties.set_tags(["gdpr"])

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {
                "name": "profile",
                "logicalType": "object",
                "tags": ["gdpr"],
                "properties": [
                    {"name": "email", "logicalType": "string", "tags": ["gdpr"]},
                ],
            },
        ],
    }
    assert actual == expected


def test_set_tags_should_give_each_property_its_own_list():
    # Arrange
    properties = Schema(name="users").integer("id").string("email").find_all_fields()

    # Act
    properties.set_tags(["gdpr"])

    # Assert
    assert properties["id"].tags is not properties["email"].tags


def test_set_tags_should_clear_every_property_when_tags_are_none():
    # Arrange
    schema = Schema(name="users").integer("id", tags=["key"]).string("email", tags=["gdpr"])
    properties = schema.find_all_fields()

    # Act
    properties.set_tags(None)

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "tags": None},
            {"name": "email", "logicalType": "string", "tags": None},
        ],
    }
    assert actual == expected


def test_set_tags_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.set_tags("gdpr")

    # Assert
    assert result is properties


def test_add_tags_should_tag_every_property_in_schema():
    # Arrange
    schema = Schema(name="users").integer("id").string("email")
    properties = schema.find_all_fields()

    # Act
    properties.add_tags("gdpr")

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "tags": ["gdpr"]},
            {"name": "email", "logicalType": "string", "tags": ["gdpr"]},
        ],
    }
    assert actual == expected


def test_add_tags_should_append_after_existing_tags():
    # Arrange
    properties = Schema(name="users").string("email", tags=["contact"]).find_all_fields()

    # Act
    properties.add_tags("gdpr")

    # Assert
    actual = properties["email"].tags
    expected = ["contact", "gdpr"]
    assert actual == expected


def test_add_tags_should_not_repeat_existing_tag():
    # Arrange
    properties = Schema(name="users").string("email", tags=["gdpr"]).find_all_fields()

    # Act
    properties.add_tags("gdpr")

    # Assert
    actual = properties["email"].tags
    expected = ["gdpr"]
    assert actual == expected


def test_add_tags_should_accept_list():
    # Arrange
    properties = Schema(name="users").string("email").find_all_fields()

    # Act
    properties.add_tags(["gdpr", "contact"])

    # Assert
    actual = properties["email"].tags
    expected = ["gdpr", "contact"]
    assert actual == expected


def test_add_tags_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.add_tags("gdpr")

    # Assert
    assert result is properties


def test_require_should_mark_every_property_as_required():
    # Arrange
    schema = Schema(name="users").integer("id").string("email")
    properties = schema.find_all_fields()

    # Act
    properties.require()

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "required": True},
            {"name": "email", "logicalType": "string", "required": True},
        ],
    }
    assert actual == expected


def test_require_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.require()

    # Assert
    assert result is properties


def test_optional_should_mark_every_property_as_optional():
    # Arrange
    schema = Schema(name="users").integer("id", required=True).string("email", required=True)
    properties = schema.find_all_fields()

    # Act
    properties.optional()

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "required": False},
            {"name": "email", "logicalType": "string", "required": False},
        ],
    }
    assert actual == expected


def test_optional_should_keep_primary_keys_required():
    # Arrange
    schema = (
        Schema(name="users")
        .integer("id", required=True, primaryKey=True)
        .string("email", required=True)
    )
    properties = schema.find_all_fields()

    # Act
    properties.optional()

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "users",
        "properties": [
            {"name": "id", "logicalType": "integer", "required": True, "primaryKey": True},
            {"name": "email", "logicalType": "string", "required": False},
        ],
    }
    assert actual == expected


def test_optional_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id", required=True).find_all_fields()

    # Act
    result = properties.optional()

    # Assert
    assert result is properties


def test_to_string_should_make_every_property_a_plain_string():
    # Arrange
    schema = (
        Schema(name="orders").int32("id").decimal("amount", 10, 2).timestamp("created_at", "millis")
    )
    properties = schema.find_all_fields()

    # Act
    properties.to_string()

    # Assert
    actual = schema.model_dump(exclude_unset=True)
    expected = {
        "name": "orders",
        "properties": [
            {"name": "id", "logicalType": "string"},
            {"name": "amount", "logicalType": "string"},
            {"name": "created_at", "logicalType": "string"},
        ],
    }
    assert actual == expected


def test_to_string_should_return_same_collection():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act
    result = properties.to_string()

    # Assert
    assert result is properties


def test_show_should_print_each_property_under_its_full_path(capsys):
    # Arrange
    properties = Schema(name="users").object("profile").integer("profile.age").find_all_fields()

    # Act
    properties.show()

    # Assert
    actual = capsys.readouterr().out
    expected = (
        "profile:\n"
        "  name: profile\n"
        "  logicalType: object\n"
        "  properties:\n"
        "  - name: age\n"
        "    logicalType: integer\n"
        "profile.age:\n"
        "  name: age\n"
        "  logicalType: integer\n"
        "\n"
    )
    assert actual == expected


def test_show_should_raise_schema_error_when_theme_is_unknown():
    # Arrange
    properties = Schema(name="users").integer("id").find_all_fields()

    # Act / Assert
    with pytest.raises(SchemaError, match="Invalid value 'draculaa'. Must be one of:"):
        properties.show("draculaa")

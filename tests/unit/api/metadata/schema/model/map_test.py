from tiozin.api.metadata.schema.model import Map, SchemaProperty


def test_map_should_hold_key_and_value():
    # Arrange
    key = SchemaProperty(logicalType="string")
    value = SchemaProperty(logicalType="integer")

    # Act
    result = Map(key=key, value=value)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "key": {"logicalType": "string"},
        "value": {"logicalType": "integer"},
    }
    assert actual == expected


def test_map_should_default_key_to_string():
    # Arrange
    value = SchemaProperty(logicalType="integer")

    # Act
    result = Map(value=value)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "key": {"logicalType": "string"},
        "value": {"logicalType": "integer"},
    }
    assert actual == expected


def test_map_should_default_value_to_string():
    # Arrange
    key = SchemaProperty(logicalType="integer")

    # Act
    result = Map(key=key)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "key": {"logicalType": "integer"},
        "value": {"logicalType": "string"},
    }
    assert actual == expected


def test_map_should_default_null_key_to_string():
    # Arrange
    value = SchemaProperty(logicalType="integer")

    # Act
    result = Map(key=None, value=value)

    # Assert
    actual = result.model_dump(exclude_unset=True)
    expected = {
        "key": {"logicalType": "string"},
        "value": {"logicalType": "integer"},
    }
    assert actual == expected

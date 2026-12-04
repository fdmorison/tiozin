import pytest

from tiozin.api.metadata.schema.model import PropertyPath
from tiozin.exceptions import SchemaError


def test_path_should_split_dotted_string_into_names():
    # Act
    result = PropertyPath("friends.name")

    # Assert
    actual = result
    expected = ("friends", "name")
    assert actual == expected


def test_path_should_accept_sequence_of_names():
    # Act
    result = PropertyPath(["friends", "name"])

    # Assert
    actual = result
    expected = ("friends", "name")
    assert actual == expected


def test_name_should_return_last_name():
    # Arrange
    path = PropertyPath("profile.address.city")

    # Act
    result = path.name

    # Assert
    actual = result
    expected = "city"
    assert actual == expected


def test_parents_should_return_path_without_last_name():
    # Arrange
    path = PropertyPath("profile.address.city")

    # Act
    result = path.parents

    # Assert
    actual = result
    expected = ("profile", "address")
    assert actual == expected


def test_parents_should_be_empty_for_top_level_name():
    # Arrange
    path = PropertyPath("city")

    # Act
    result = path.parents

    # Assert
    actual = result
    expected = ()
    assert actual == expected


def test_str_should_join_names_with_dots():
    # Arrange
    path = PropertyPath(["profile", "address", "city"])

    # Act
    result = str(path)

    # Assert
    actual = result
    expected = "profile.address.city"
    assert actual == expected


def test_path_should_drop_array_marker_from_name():
    # Act
    result = PropertyPath("friends[].name")

    # Assert
    actual = result
    expected = ("friends", "name")
    assert actual == expected


def test_path_should_drop_max_items_marker_from_name():
    # Act
    result = PropertyPath("friends[10].name")

    # Assert
    actual = result
    expected = ("friends", "name")
    assert actual == expected


@pytest.mark.parametrize(
    "path",
    [
        "friends[ ].name",
        "friends [].name",
        "friends [10].name",
        "friends[ 10 ].name",
    ],
)
def test_path_should_drop_marker_with_spaces_from_name(path):
    # Act
    result = PropertyPath(path)

    # Assert
    actual = result
    expected = ("friends", "name")
    assert actual == expected


@pytest.mark.parametrize(
    "path",
    [
        "friends[].name",
        "friends[10].name",
        "friends [ 10 ].name",
    ],
)
def test_is_array_should_pass_when_position_is_marked(path):
    # Arrange
    path = PropertyPath(path)

    # Act / Assert
    assert path.is_array(0)


def test_is_array_should_not_pass_when_position_is_not_marked():
    # Arrange
    path = PropertyPath("friends.name")

    # Act / Assert
    assert not path.is_array(0)


def test_is_array_should_not_pass_when_name_of_unmarked_position_repeats_marked_name():
    # Arrange
    path = PropertyPath("items[].items.name")

    # Act / Assert
    assert not path.is_array(1)


def test_max_items_should_return_marked_number():
    # Arrange
    path = PropertyPath("friends[10].name")

    # Act
    result = path.max_items(0)

    # Assert
    actual = result
    expected = 10
    assert actual == expected


def test_max_items_should_return_marked_number_when_marker_has_spaces():
    # Arrange
    path = PropertyPath("friends [ 10 ].name")

    # Act
    result = path.max_items(0)

    # Assert
    actual = result
    expected = 10
    assert actual == expected


@pytest.mark.parametrize(
    "path",
    [
        "friends[].name",
        "friends.name",
    ],
)
def test_max_items_should_return_none_when_no_number_is_marked(path):
    # Arrange
    path = PropertyPath(path)

    # Act
    result = path.max_items(0)

    # Assert
    actual = result
    expected = None
    assert actual == expected


@pytest.mark.parametrize(
    "path",
    [
        "",
        "a..b",
        ".a",
        "a.",
        [],
        ["a", ""],
        "[]",
        "[].name",
    ],
)
def test_path_should_raise_schema_error_when_a_name_is_empty(path):
    # Act / Assert
    with pytest.raises(SchemaError):
        PropertyPath(path)


@pytest.mark.parametrize(
    "path",
    [
        "tags[abc].name",
        "tags[1a].name",
        "tags[.name",
        "tags].name",
        "tags[][].name",
    ],
)
def test_path_should_raise_schema_error_when_array_marker_is_invalid(path):
    # Act / Assert
    with pytest.raises(SchemaError, match="Invalid array marker in property path"):
        PropertyPath(path)

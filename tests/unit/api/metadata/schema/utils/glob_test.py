import pytest

from tiozin.api.metadata.schema.utils import glob_match


def test_glob_match_should_pass_when_names_match_glob():
    # Arrange
    names = ["payload", "first_name"]
    globs = ["payload", "*_name"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


def test_glob_match_should_not_pass_when_names_do_not_match_glob():
    # Arrange
    names = ["payload", "age"]
    globs = ["payload", "*_name"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert not result


def test_glob_match_should_pass_when_glob_without_wildcard_equals_names():
    # Arrange
    names = ["created_at"]
    globs = ["created_at"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


def test_glob_match_should_not_pass_when_glob_without_wildcard_matches_only_last_name():
    # Arrange
    names = ["payload", "created_at"]
    globs = ["created_at"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert not result


@pytest.mark.parametrize(
    "names, globs",
    [
        (["id"], ["*"]),
        (["payload", "address", "name"], ["payload", "*", "name"]),
        (["payload", "address", "city"], ["payload", "address", "*"]),
    ],
)
def test_glob_match_should_pass_when_star_matches_one_name(names: list[str], globs: list[str]):
    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


@pytest.mark.parametrize(
    "names, globs",
    [
        (["payload", "name"], ["*"]),
        (["payload", "name"], ["payload", "*", "name"]),
        (["payload", "address", "geo", "name"], ["payload", "*", "name"]),
        (["payload", "address", "geo", "lat"], ["payload", "address", "*"]),
    ],
)
def test_glob_match_should_not_pass_when_star_would_cross_separator(
    names: list[str], globs: list[str]
):
    # Act
    result = glob_match(names, globs)

    # Assert
    assert not result


@pytest.mark.parametrize(
    "names, expected",
    [
        (["name"], True),
        (["nickname"], False),
    ],
)
def test_glob_match_should_match_one_character_with_question_mark(names: list[str], expected: bool):
    # Arrange
    globs = ["?ame"]

    # Act
    result = glob_match(names, globs)

    # Assert
    actual = result
    assert actual == expected


@pytest.mark.parametrize(
    "glob, name, expected",
    [
        ("[fl]*", "first_name", True),
        ("[fl]*", "last_name", True),
        ("[fl]*", "address", False),
        ("[a-f]*", "address", True),
        ("[a-f]*", "first_name", True),
        ("[a-f]*", "last_name", False),
        ("[!fl]*", "address", True),
        ("[!fl]*", "first_name", False),
        ("[!fl]*", "last_name", False),
    ],
)
def test_glob_match_should_match_character_classes(glob: str, name: str, expected: bool):
    # Arrange
    names = ["payload", name]
    globs = ["payload", glob]

    # Act
    result = glob_match(names, globs)

    # Assert
    actual = result
    assert actual == expected


@pytest.mark.parametrize(
    "names",
    [
        ["id"],
        ["payload", "address"],
        ["payload", "address", "city"],
    ],
)
def test_glob_match_should_pass_when_glob_is_globstar(names: list[str]):
    # Arrange
    globs = ["**"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


@pytest.mark.parametrize(
    "names",
    [
        ["created_at"],
        ["payload", "created_at"],
        ["payload", "audit", "created_at"],
    ],
)
def test_glob_match_should_pass_when_glob_starts_with_globstar(names: list[str]):
    # Arrange
    globs = ["**", "created_at"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


@pytest.mark.parametrize(
    "names",
    [
        ["payload", "name"],
        ["payload", "address", "name"],
        ["payload", "address", "geo", "name"],
    ],
)
def test_glob_match_should_pass_when_globstar_matches_zero_or_more_names(names: list[str]):
    # Arrange
    globs = ["payload", "**", "name"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert result


def test_glob_match_should_not_pass_when_names_differ_only_by_case():
    # Arrange
    names = ["EMAIL_ADDRESS"]
    globs = ["email*"]

    # Act
    result = glob_match(names, globs)

    # Assert
    assert not result


def test_glob_match_should_pass_when_case_sensitive_is_false():
    # Arrange
    names = ["EMAIL_ADDRESS"]
    globs = ["email*"]

    # Act
    result = glob_match(names, globs, case_sensitive=False)

    # Assert
    assert result

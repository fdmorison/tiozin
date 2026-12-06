import pytest

from tiozin.api.metadata.schema.model.classification_terms import has_term


def test_has_term_should_pass_when_name_is_the_term():
    # Arrange
    name = "email"

    # Act
    result = has_term(name, {"email"}, set())

    # Assert
    assert result


def test_has_term_should_pass_when_term_is_a_word_of_snake_case_name():
    # Arrange
    name = "customer_email"

    # Act
    result = has_term(name, {"email"}, set())

    # Assert
    assert result


@pytest.mark.parametrize("name", ["customerEmail", "CustomerEmail"])
def test_has_term_should_pass_when_term_is_a_word_of_camel_case_name(name):
    # Act
    result = has_term(name, {"email"}, set())

    # Assert
    assert result


@pytest.mark.parametrize(
    "name, term",
    [
        ("e-mail", "email"),
        ("E Mail", "email"),
        ("first_name", "firstname"),
    ],
)
def test_has_term_should_pass_when_separators_split_the_term(name, term):
    # Act
    result = has_term(name, {term}, set())

    # Assert
    assert result


def test_has_term_should_pass_when_name_differs_in_case():
    # Arrange
    name = "DT_NASCIMENTO"

    # Act
    result = has_term(name, {"nascimento"}, set())

    # Assert
    assert result


def test_has_term_should_pass_when_name_has_accents():
    # Arrange
    name = "endereço"

    # Act
    result = has_term(name, {"endereco"}, set())

    # Assert
    assert result


@pytest.mark.parametrize(
    "name, term",
    [
        ("email2", "email"),
        ("address_1", "address"),
    ],
)
def test_has_term_should_pass_when_name_has_trailing_digits(name, term):
    # Act
    result = has_term(name, {term}, set())

    # Assert
    assert result


def test_has_term_should_pass_when_word_is_plural_of_the_term():
    # Arrange
    name = "phones"

    # Act
    result = has_term(name, {"phone"}, set())

    # Assert
    assert result


def test_has_term_should_pass_when_name_is_a_whole_name():
    # Arrange
    name = "name"

    # Act
    result = has_term(name, set(), {"name"})

    # Assert
    assert result


def test_has_term_should_not_pass_when_whole_name_is_a_word_of_longer_name():
    # Arrange
    name = "file_name"

    # Act
    result = has_term(name, set(), {"name"})

    # Assert
    assert not result


@pytest.mark.parametrize(
    "name, term",
    [
        ("zip_code", "ip"),
        ("compass", "pass"),
    ],
)
def test_has_term_should_not_pass_when_term_is_part_of_a_word(name, term):
    # Act
    result = has_term(name, {term}, set())

    # Assert
    assert not result


def test_has_term_should_not_pass_when_whole_name_is_part_of_a_word():
    # Arrange
    name = "hotel"

    # Act
    result = has_term(name, set(), {"tel"})

    # Assert
    assert not result


def test_has_term_should_not_pass_when_nothing_matches():
    # Arrange
    name = "bio"

    # Act
    result = has_term(name, {"email"}, {"name"})

    # Assert
    assert not result

import pytest

from tiozin.api.metadata.schema.model import Case, IntegerFormat, LogicalType, NumberFormat


@pytest.mark.parametrize(
    "case, expected",
    [
        (Case.SNAKE, "first_name"),
        (Case.CAMEL, "firstName"),
        (Case.PASCAL, "FirstName"),
        (Case.MACRO, "FIRST_NAME"),
        (Case.KEBAB, "first-name"),
        (Case.COBOL, "FIRST-NAME"),
        (Case.FLAT, "firstname"),
        (Case.UPPERFLAT, "FIRSTNAME"),
    ],
)
def test_convert_should_write_name_in_case(case, expected):
    # Act
    result = case.convert("first_name")

    # Assert
    actual = result
    assert actual == expected


@pytest.mark.parametrize(
    "name",
    [
        "firstName",
        "FirstName",
        "FIRST_NAME",
        "first-name",
        "First Name",
        "first.name",
        "first@name!",
    ],
)
def test_convert_should_split_words_of_any_case_and_separator(name):
    # Act
    result = Case.SNAKE.convert(name)

    # Assert
    actual = result
    expected = "first_name"
    assert actual == expected


def test_convert_should_split_acronym_from_next_word():
    # Act
    result = Case.SNAKE.convert("HTTPServer")

    # Assert
    actual = result
    expected = "http_server"
    assert actual == expected


def test_convert_should_replace_accents_with_plain_letters():
    # Act
    result = Case.CAMEL.convert("São Paulo")

    # Assert
    actual = result
    expected = "saoPaulo"
    assert actual == expected


@pytest.mark.parametrize(
    "case, expected",
    [
        (Case.SNAKE, "_1st_place"),
        (Case.CAMEL, "_1stPlace"),
        (Case.PASCAL, "_1stPlace"),
        (Case.MACRO, "_1ST_PLACE"),
        (Case.KEBAB, "_1st-place"),
        (Case.COBOL, "_1ST-PLACE"),
        (Case.FLAT, "_1stplace"),
        (Case.UPPERFLAT, "_1STPLACE"),
    ],
)
def test_convert_should_prefix_underscore_when_name_starts_with_digit(case, expected):
    # Act
    result = case.convert("1st place")

    # Assert
    actual = result
    assert actual == expected


@pytest.mark.parametrize("case", list(Case))
@pytest.mark.parametrize("name", ["%", "$$$"])
def test_convert_should_write_underscore_when_name_has_only_special_characters(case, name):
    # Act
    result = case.convert(name)

    # Assert
    actual = result
    expected = "_"
    assert actual == expected


def test_logical_type_repr_should_quote_value():
    # Act
    result = repr(LogicalType.MAP)

    # Assert
    actual = result
    expected = "'map'"
    assert actual == expected


@pytest.mark.parametrize(
    "integer_format, expected",
    [
        (IntegerFormat.INT8, 8),
        (IntegerFormat.INT64, 64),
        (IntegerFormat.UINT32, 32),
    ],
)
def test_integer_format_should_carry_bits(integer_format, expected):
    # Act
    result = integer_format.bits

    # Assert
    actual = result
    assert actual == expected


def test_integer_format_should_be_signed_when_format_is_int():
    # Act
    result = IntegerFormat.INT64.signed

    # Assert
    assert result is True


def test_integer_format_should_be_unsigned_when_format_is_uint():
    # Act
    result = IntegerFormat.UINT8.signed

    # Assert
    assert result is False


@pytest.mark.parametrize(
    "smaller, larger",
    [
        (IntegerFormat.INT8, IntegerFormat.INT16),
        (IntegerFormat.UINT32, IntegerFormat.UINT64),
    ],
)
def test_integer_format_lt_should_pass_when_format_is_smaller_with_same_sign(smaller, larger):
    # Act
    result = smaller < larger

    # Assert
    assert result


def test_integer_format_lt_should_not_pass_when_format_has_more_bits():
    # Act
    result = IntegerFormat.INT16 < IntegerFormat.INT8

    # Assert
    assert not result


@pytest.mark.parametrize(
    "smaller, larger",
    [
        (IntegerFormat.UINT8, IntegerFormat.INT16),
        (IntegerFormat.INT8, IntegerFormat.UINT16),
    ],
)
def test_integer_format_lt_should_not_pass_when_signs_differ(smaller, larger):
    # Act
    result = smaller < larger

    # Assert
    assert not result


@pytest.mark.parametrize(
    "number_format, expected",
    [
        (NumberFormat.FLOAT32, 32),
        (NumberFormat.FLOAT64, 64),
    ],
)
def test_number_format_should_carry_bits(number_format, expected):
    # Act
    result = number_format.bits

    # Assert
    actual = result
    assert actual == expected


def test_number_format_lt_should_pass_when_format_has_fewer_bits():
    # Act
    result = NumberFormat.FLOAT32 < NumberFormat.FLOAT64

    # Assert
    assert result


def test_number_format_lt_should_not_pass_when_format_has_more_bits():
    # Act
    result = NumberFormat.FLOAT64 < NumberFormat.FLOAT32

    # Assert
    assert not result


def test_number_format_lt_should_not_pass_when_formats_are_equal():
    # Act
    result = NumberFormat.FLOAT32 < NumberFormat.FLOAT32

    # Assert
    assert not result


def test_number_format_lt_should_not_pass_when_other_is_integer_format():
    # Act
    result = NumberFormat.FLOAT32 < IntegerFormat.INT64

    # Assert
    assert not result

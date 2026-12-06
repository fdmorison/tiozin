from typing import Self, TypeAlias

import inflection

from tiozin.api.enums import LowerEnum
from tiozin.utils import slugify

NAME_WITHOUT_WORDS = "_"

# ===============================================
#           Open Data Contract Standard
# ===============================================


class LogicalType(LowerEnum):
    """
    Logical data types defined by the Open Data Contract Standard v3.2.0.

    A logical type does not depend on any engine. Engine details, such as the
    width of an integer, go in the physical type of the property.

    Wherever a logical type is expected, its name as a string works too.

    Examples:

        ```python
        SchemaProperty(name="age", logicalType=LogicalType.INTEGER)
        SchemaProperty(name="age", logicalType="integer")

        schema.add("age", LogicalType.INTEGER)
        schema["age"].cast("string")
        ```
    """

    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"
    TIMESTAMP = "timestamp"
    TIME = "time"
    OBJECT = "object"
    ARRAY = "array"
    MAP = "map"
    VECTOR = "vector"


class SemanticType(LowerEnum):
    """
    Role of a property in the data model, as the Open Data Contract Standard
    v3.2.0 defines it.

    - column: a plain column, the default.
    - measure: a value to aggregate, such as an amount.
    - dimension: a value to group or filter by, such as a country.
    """

    COLUMN = "column"
    MEASURE = "measure"
    DIMENSION = "dimension"


class IntegerFormat(LowerEnum):
    """
    Size and sign of an integer, named as the Rust integer types, as the Open
    Data Contract Standard v3.2.0 defines them.
    """

    INT8 = "i8", 8, True
    INT16 = "i16", 16, True
    INT32 = "i32", 32, True
    INT64 = "i64", 64, True
    INT128 = "i128", 128, True
    UINT8 = "u8", 8, False
    UINT16 = "u16", 16, False
    UINT32 = "u32", 32, False
    UINT64 = "u64", 64, False
    UINT128 = "u128", 128, False

    def __new__(cls, value: str, bits: int, signed: bool) -> Self:
        member = str.__new__(cls, value)
        member._value_ = value
        member.bits = bits
        member.signed = signed
        return member

    def __lt__(self, other: object) -> bool:
        """
        Whether this format holds fewer bits than the other and has the same
        sign, such as i32 < i64. A signed and an unsigned format are never
        smaller than each other.
        """
        return (
            isinstance(other, IntegerFormat)
            and self.signed == other.signed
            and self.bits < other.bits
        )


class NumberFormat(LowerEnum):
    """
    Size of a floating point number, named as the Rust float types, as the
    Open Data Contract Standard v3.2.0 defines them.
    """

    FLOAT32 = "f32", 32
    FLOAT64 = "f64", 64

    def __new__(cls, value: str, bits: int) -> Self:
        member = str.__new__(cls, value)
        member._value_ = value
        member.bits = bits
        return member

    def __lt__(self, other: object) -> bool:
        """
        Whether this format holds fewer bits than the other, such as f32 < f64.
        """
        return isinstance(other, NumberFormat) and self.bits < other.bits


class VectorElementType(LowerEnum):
    """
    Type of each element of a vector, as the Open Data Contract Standard
    v3.2.0 defines it.
    """

    BFLOAT16 = "bfloat16"
    BINARY = "binary"
    FLOAT16 = "float16"
    FLOAT32 = "float32"
    FLOAT64 = "float64"
    INT8 = "int8"
    UINT8 = "uint8"


class DistanceMetric(LowerEnum):
    """
    How the distance between two vectors is measured, as the Open Data
    Contract Standard v3.2.0 defines it.
    """

    COSINE = "cosine"
    DOT_PRODUCT = "dotProduct"
    EUCLIDEAN = "euclidean"
    HAMMING = "hamming"
    MANHATTAN = "manhattan"


class RelationshipType(LowerEnum):
    """
    Kind of a relationship between properties, as the Open Data Contract
    Standard v3.2.0 defines it.
    """

    FOREIGN_KEY = "foreignKey"


class QualityType(LowerEnum):
    """
    Kind of a data quality rule, as the Open Data Contract Standard v3.2.0
    defines it.

    - text: only a description.
    - library: a metric the standard defines, the default.
    - sql: a query.
    - custom: a rule in the language of an engine, such as soda.
    """

    TEXT = "text"
    LIBRARY = "library"
    SQL = "sql"
    CUSTOM = "custom"


class QualityDimension(LowerEnum):
    """
    Data quality dimension a rule belongs to, as the Open Data Contract
    Standard v3.2.0 defines it.
    """

    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    CONFORMITY = "conformity"
    CONSISTENCY = "consistency"
    COVERAGE = "coverage"
    TIMELINESS = "timeliness"
    UNIQUENESS = "uniqueness"


class QualityMetric(LowerEnum):
    """
    Metric a library rule measures, as the Open Data Contract Standard v3.2.0
    defines it.
    """

    NULL_VALUES = "nullValues"
    MISSING_VALUES = "missingValues"
    INVALID_VALUES = "invalidValues"
    DUPLICATE_VALUES = "duplicateValues"
    ROW_COUNT = "rowCount"


# ===============================================
#           Tiozin Customizations
# ===============================================


class TiozinTimeUnit(LowerEnum):
    """
    Unit of a timestamp or a time. A Tiozin convention, since the Open Data
    Contract Standard has no place for it, written as the `timeUnit` custom
    property.
    """

    MILLIS = "millis"
    MICROS = "micros"
    NANOS = "nanos"


class TiozinClassification(LowerEnum):
    """
    Classifications that `Schema.auto_classify` gives to the properties it
    finds by their names. Defined by Tiozin, since the Open Data Contract
    Standard takes any text as a classification.

    - sensitive: data whose exposure causes serious harm, such as a password,
      a card number, a bank account or a health condition.
    - pii: other personal data, such as a name, an email, an address or an
      identity document.
    """

    SENSITIVE = "sensitive"
    PII = "pii"


class TiozinLogicalType(LowerEnum):
    """
    Logical types of Tiozin, named as the type shortcuts of the schema
    builder, such as "int32" or "decimal". Each one is a logical type of the
    standard with its options and conventions already set.

    Examples:

        ```python
        schema["age"].to_type(TiozinLogicalType.INT32)
        schema["age"].to_type("int32")
        ```
    """

    TIME_MILLIS = f"time_{TiozinTimeUnit.MILLIS}"
    TIME_MICROS = f"time_{TiozinTimeUnit.MICROS}"
    TIME_NANOS = f"time_{TiozinTimeUnit.NANOS}"
    TIMESTAMP_MILLIS = f"timestamp_{TiozinTimeUnit.MILLIS}"
    TIMESTAMP_MICROS = f"timestamp_{TiozinTimeUnit.MICROS}"
    TIMESTAMP_NANOS = f"timestamp_{TiozinTimeUnit.NANOS}"
    TIMESTAMP_NTZ = "timestamp_ntz"
    INT8 = "int8"
    INT16 = "int16"
    INT32 = "int32"
    INT64 = "int64"
    INT128 = "int128"
    UINT8 = "uint8"
    UINT16 = "uint16"
    UINT32 = "uint32"
    UINT64 = "uint64"
    UINT128 = "uint128"
    FLOAT32 = "float32"
    FLOAT64 = "float64"
    DECIMAL = "decimal"
    UUID = "uuid"
    VARCHAR = "varchar"
    CHAR = "char"
    BINARY = "binary"
    FIXED = "fixed"


TypeName: TypeAlias = LogicalType | TiozinLogicalType | str


class TiozinCustomProperty(LowerEnum):
    """
    Tiozin conventions: attributes of a type that the Open Data Contract
    Standard has no place for. Tiozin writes them as custom properties of the
    same name, without vendor, and every converter reads and writes them with
    the same meaning.

    - typeName and namespace: the name and namespace of a named type, such as
      an Avro record, enum or fixed type.
    - binary: true for a string of raw bytes.
    - precision and scale: the digits of a decimal number.
    - typeSize: the size in bytes of a fixed-size binary type.
    - timeUnit: the unit of a timestamp or a time.
    """

    TYPE_NAME = "typeName"
    NAMESPACE = "namespace"
    BINARY = TiozinLogicalType.BINARY
    PRECISION = "precision"
    SCALE = "scale"
    TYPE_SIZE = "typeSize"
    TIME_UNIT = "timeUnit"


class TypeField(LowerEnum):
    """
    Fields of a property that belong to its type. Changing the type of a
    property drops them.
    """

    PHYSICAL_TYPE = "physicalType"
    LOGICAL_TYPE_OPTIONS = "logicalTypeOptions"
    BINARY = TiozinCustomProperty.BINARY
    PRECISION = TiozinCustomProperty.PRECISION
    SCALE = TiozinCustomProperty.SCALE
    TYPE_SIZE = TiozinCustomProperty.TYPE_SIZE
    TIME_UNIT = TiozinCustomProperty.TIME_UNIT
    PROPERTIES = "properties"
    ITEMS = "items"
    MAP = "map"


class Case(LowerEnum):
    """
    Naming conventions that property names can be normalized to. Defined by
    Tiozin, not by the Open Data Contract Standard, and never written to a
    schema.

    - snake: lowercase words delimited by underscores, as `first_name`.
    - camel: words without delimiters, all capitalized but the first, as `firstName`.
    - pascal: capitalized words without delimiters, as `FirstName`.
    - macro: uppercase words delimited by underscores, as `FIRST_NAME`.
    - kebab: lowercase words delimited by hyphens, as `first-name`.
    - cobol: uppercase words delimited by hyphens, as `FIRST-NAME`.
    - flat: lowercase words without delimiters, as `firstname`.
    - upperflat: uppercase words without delimiters, as `FIRSTNAME`.

    Examples:

        ```python
        Case.CAMEL.convert("first_name")
        # 'firstName'

        schema.normalize_field_names("kebab")
        ```
    """

    SNAKE = "snake"
    CAMEL = "camel"
    PASCAL = "pascal"
    MACRO = "macro"
    KEBAB = "kebab"
    COBOL = "cobol"
    FLAT = "flat"
    UPPERFLAT = "upperflat"

    def convert(self, name: str) -> str:
        """
        Writes the name in this case.

        Accents are replaced by plain letters, separators and special
        characters split the words, and a name that starts with a digit gets
        an underscore in front. A name made only of special characters
        becomes an underscore.

        Examples:

            ```python
            Case.CAMEL.convert("First Name")
            # 'firstName'

            Case.MACRO.convert("firstName")
            # 'FIRST_NAME'

            Case.SNAKE.convert("Ação Nº1")
            # 'acao_no1'

            Case.SNAKE.convert("1st place")
            # '_1st_place'

            Case.SNAKE.convert("!!!")
            # '_'
            ```
        """
        snake_name = slugify(name).removeprefix("_")

        if not snake_name:
            return NAME_WITHOUT_WORDS

        match self:
            case Case.CAMEL:
                converted_name = inflection.camelize(snake_name, uppercase_first_letter=False)
            case Case.PASCAL:
                converted_name = inflection.camelize(snake_name)
            case Case.MACRO:
                converted_name = snake_name.upper()
            case Case.KEBAB:
                converted_name = snake_name.replace("_", "-")
            case Case.COBOL:
                converted_name = snake_name.replace("_", "-").upper()
            case Case.FLAT:
                converted_name = snake_name.replace("_", "")
            case Case.UPPERFLAT:
                converted_name = snake_name.replace("_", "").upper()
            case _:
                converted_name = snake_name

        return f"_{converted_name}" if converted_name[:1].isdigit() else converted_name

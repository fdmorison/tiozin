from __future__ import annotations

import warnings
from collections.abc import Iterable
from typing import Any, Literal, Unpack

import pydantic as pyd
from pygments.styles import get_all_styles
from rich.console import Console
from rich.syntax import RICH_SYNTAX_THEMES, Syntax

from tiozin.utils import default, dump_yaml

from ..converters import SchemaConverter
from ..exceptions import SchemaError
from ..merges import BackwardCompatibleEvolution, DocumentationMerge
from ..typehint import BasePropertyKwargs
from ..utils import SchemaYamlLexer
from .context import Context
from .element import DEFAULT_THEME, TERMINAL_BACKGROUND, Element
from .enums import (
    Case,
    DistanceMetric,
    IntegerFormat,
    LogicalType,
    NumberFormat,
    TiozinTimeUnit,
    VectorElementType,
)
from .options import LogicalTypeOptions
from .path import PropertyPath
from .properties import SchemaProperties
from .property import SchemaProperty
from .relationship import Relationship

DEFAULT_PHYSICAL_TYPE = "table"


class Schema(Element):
    """
    An Open Data Contract Standard schema that is easy to navigate and edit.

    Operations change the schema in place and return it, so calls can be
    chained. Use `clone` to keep the original.

    Find properties with a dotted path, such as "friends.name". Paths go
    through arrays and maps, and names are case-sensitive.

    Examples:

        ```python
        schema = (
            Schema(name="users")
            .string("name", required=True)
            .object("profile")
            .integer("profile.age")
            .array("friends", of="object")
            .string("friends.name", classification="pii")
        )

        schema["friends.name"].classification
        # 'pii'

        "profile.age" in schema
        # True
        ```

        Load a schema from another format and convert it back:

        ```python
        schema = Schema.from_avro(avro_schema)
        schema.normalize_field_names("snake").to_spark()
        ```
    """

    physicalType: str | None = pyd.Field(
        DEFAULT_PHYSICAL_TYPE,
        description="Kind of object in storage, such as table, view, topic or file.",
    )
    logicalType: Literal[LogicalType.OBJECT] | None = pyd.Field(
        None,
        description="Type of the schema, which is always object.",
    )
    dataGranularityDescription: str | None = pyd.Field(
        None,
        description="What one row of the data represents.",
    )
    properties: list[SchemaProperty] | None = pyd.Field(
        None,
        description="Properties of the schema.",
    )
    context: Context | str | None = pyd.Field(
        None,
        description="Guidance for AI agents and tools on how to use the schema.",
    )

    @property
    def root(self) -> SchemaProperty:
        """
        The properties of this schema as one object property. Editing it
        edits the schema.

        Examples:

            ```python
            schema.root.logicalType
            # 'object'

            schema.root.add(SchemaProperty(name="email", logicalType="string"))
            "email" in schema
            # True
            ```
        """
        if self.properties is None:
            self.properties = []

        return SchemaProperty.model_construct(
            logicalType=LogicalType.OBJECT, properties=self.properties
        )

    def to_format(self, format: str, **options) -> Any:
        """
        Converts this schema to another format.

        Supported formats include:
        - "spark": returns a Spark struct type in JSON, as a dict
        - "avro": returns an Avro record schema in JSON, as a dict

        Each format also has a shortcut, such as `to_avro()`. Options are
        settings specific to the format, such as `time_type` for "spark", and
        formats ignore the options they do not know.

        Raises SchemaError if the format is not supported.

        Examples:

            ```python
            schema = Schema(name="users").string("id")

            schema.to_format("avro")["type"]
            # 'record'

            schema.to_format("spark", time_type="time")

            StructType.fromJson(schema.to_spark())
            # StructType([StructField('id', StringType(), True)])
            ```
        """
        return SchemaConverter.for_format(format).dump(self, **options)

    @classmethod
    def from_format(cls, format: str, schema: Any, **options) -> Schema:
        """
        Creates a schema from another format.

        Supported formats include:
        - "spark": expects a Spark struct type in JSON, as a dict or a string
        - "avro": expects an Avro record schema in JSON, as a dict or a string

        Each format also has a shortcut, such as `from_avro()`. A string must
        hold the JSON document, not a path to a file. Options are settings
        specific to the format, and formats ignore the options they do not
        know.

        Raises SchemaError if the format is not supported.

        Examples:

            ```python
            Schema.from_format(
                "avro",
                {"type": "record", "name": "users", "fields": [{"name": "id", "type": "long"}]},
            )

            Schema.from_avro('{"type": "record", "name": "users", "fields": []}')

            Schema.from_spark(spark_df.schema.jsonValue())
            ```
        """
        return SchemaConverter.for_format(format).load(schema, **options)

    @classmethod
    def from_spark(cls, schema: dict[str, Any] | str, **options) -> Schema:
        return cls.from_format("spark", schema, **options)

    @classmethod
    def from_avro(cls, schema: dict[str, Any] | str, **options) -> Schema:
        return cls.from_format("avro", schema, **options)

    def to_spark(self, time_type: str = None, **options) -> dict[str, Any]:
        """
        Converts this schema to a Spark struct type in JSON, as a dict.

        The time type is the Spark type of a time property: "timestamp_ntz"
        by default, or "time", "long" or "string". No single Spark type reads
        a time from every source, so pick the one the source supports.
        """
        return self.to_format("spark", time_type=time_type, **options)

    def to_avro(self, **options) -> dict[str, Any]:
        return self.to_format("avro", **options)

    def flatten(self) -> SchemaProperties:
        """
        Every property by its full path, such as "friends.name". Parents come
        before their children.

        Deprecated, and removed in the next major version. Use `find_all_fields()`.

        Examples:

            ```python
            schema = Schema(name="users").string("name").array("friends", of="object")
            schema.string("friends.name")

            list(schema.flatten())
            # ['name', 'friends', 'friends.name']
            ```
        """
        warnings.warn(
            "`flatten` is deprecated and will be removed in the next major version. "
            "Use `find_all_fields()` instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.root.find_all_fields()

    def find(self, pattern: str = None, case_sensitive: bool = None) -> SchemaProperties:
        """
        The properties whose full path matches the glob pattern, in schema
        order. Without a pattern, every property.

        "*" matches any part of a single name, "?" one character, and "[abc]"
        one of the characters. None of them crosses a ".". "**" matches zero
        or more names. Matching is case-sensitive unless `case_sensitive` is
        False.

        Examples:

            ```python
            schema = Schema(name="events")
            schema.string("payload.first_name").string("payload.last_name")
            schema.string("payload.address.name")

            list(schema.find("*"))
            # ['payload']

            list(schema.find("payload.*_name"))
            # ['payload.first_name', 'payload.last_name']

            list(schema.find("payload.*.name"))
            # ['payload.address.name']

            list(schema.find("**.name"))
            # ['payload.address.name']

            list(schema.find("PAYLOAD.FIRST_NAME", case_sensitive=False))
            # ['payload.first_name']
            ```
        """
        return self.root.find(pattern, case_sensitive)

    def find_all_fields(self) -> SchemaProperties:
        """
        Every property by its full path, such as "friends.name". Parents come
        before their children.

        Examples:

            ```python
            schema = Schema(name="users").string("name").array("friends", of="object")
            schema.string("friends.name")

            list(schema.find_all_fields())
            # ['name', 'friends', 'friends.name']
            ```
        """
        return self.root.find_all_fields()

    def find_primary_keys(self) -> SchemaProperties:
        """
        The properties in the primary key by their full path, in the order of
        their `primaryKeyPosition`. Properties without a position come last,
        in schema order.

        Examples:

            ```python
            schema = Schema(name="orders")
            schema.integer("id", primaryKey=True, primaryKeyPosition=2)
            schema.string("tenant_id", primaryKey=True, primaryKeyPosition=1)

            list(schema.find_primary_keys())
            # ['tenant_id', 'id']
            ```
        """
        return self.root.find_primary_keys()

    def find_partition_columns(self) -> SchemaProperties:
        """
        The properties the data is partitioned by, by their full path, in the
        order of their `partitionKeyPosition`. Properties without a position
        come last, in schema order.

        Examples:

            ```python
            schema = Schema(name="events")
            schema.integer("month", partitioned=True, partitionKeyPosition=2)
            schema.integer("year", partitioned=True, partitionKeyPosition=1)

            list(schema.find_partition_columns())
            # ['year', 'month']
            ```
        """
        return self.root.find_partition_columns()

    def find_fields_classified_as(self, classification: str) -> SchemaProperties:
        """
        The properties with the given `classification`, such as "pii", by
        their full path, in schema order.

        Examples:

            ```python
            schema = Schema(name="users").string("email", classification="pii")

            list(schema.find_fields_classified_as("pii"))
            # ['email']
            ```
        """
        return self.root.find_fields_classified_as(classification)

    def find_required_fields(self) -> SchemaProperties:
        """
        The properties marked as required, by their full path, in schema
        order.

        Examples:

            ```python
            schema = Schema(name="users").integer("id", required=True).string("bio")

            list(schema.find_required_fields())
            # ['id']
            ```
        """
        return self.root.find_required_fields()

    def find_undocumented_fields(self) -> SchemaProperties:
        """
        The properties without a description, by their full path, in schema
        order. A blank description counts as no description.

        Examples:

            ```python
            schema = Schema(name="users").integer("id", description="User id.").string("bio")

            list(schema.find_undocumented_fields())
            # ['bio']
            ```
        """
        return self.root.find_undocumented_fields()

    def find_sensitive_candidates(self, terms: str | list[str] = None) -> SchemaProperties:
        """
        The properties whose name suggests sensitive data, such as a
        password, a card number, a bank account or a health condition,
        by their full path, in schema order.

        Only properties that hold a value and have no classification yet are
        candidates. Names are compared by whole words, in any case and with
        any separator. Extra `terms` are searched along with the built-in
        ones.

        Examples:

            ```python
            schema = Schema(name="users").string("card_number").string("Password").string("bio")

            list(schema.find_sensitive_candidates())
            # ['card_number', 'Password']

            schema.find_sensitive_candidates().classify("sensitive")
            ```
        """
        return self.root.find_sensitive_candidates(terms)

    def find_pii_candidates(self, terms: str | list[str] = None) -> SchemaProperties:
        """
        The properties whose name suggests personal data, such as a name, an
        email, a phone or an address, by their full path, in schema order.
        The ones `find_sensitive_candidates` returns are left out.

        Only properties that hold a value and have no classification yet are
        candidates. Names are compared by whole words, in any case and with
        any separator. Extra `terms` are searched along with the built-in
        ones.

        Examples:

            ```python
            schema = Schema(name="users").string("customerEmail").string("cpf").string("Password")

            list(schema.find_pii_candidates())
            # ['customerEmail', 'cpf']

            schema.find_pii_candidates().classify("pii")
            ```
        """
        return self.root.find_pii_candidates(terms)

    def auto_classify(self) -> Schema:
        """
        Classifies the properties by their names: "sensitive" for the ones
        `find_sensitive_candidates` returns and "pii" for the ones
        `find_pii_candidates` returns. A property that already has a
        classification keeps it.

        Examples:

            ```python
            schema = Schema(name="users").string("Password").string("cpf").string("bio")
            schema.auto_classify()

            schema["Password"].classification
            # 'sensitive'

            schema["cpf"].classification
            # 'pii'

            schema["bio"].classification
            # None
            ```
        """
        self.root.auto_classify()
        return self

    def normalize_field_names(self, case: str = None) -> Schema:
        """
        Renames every property to the given case, snake by default. See `Case`
        for the cases available.

        Raises SchemaError when two siblings end up with the same name.

        Examples:

            ```python
            schema = Schema(name="users").string("First Name").object("Home Address")
            schema.string("Home Address.Zip Code")

            list(schema.normalize_field_names().find_all_fields())
            # ['first_name', 'home_address', 'home_address.zip_code']

            list(schema.normalize_field_names("camel").find_all_fields())
            # ['firstName', 'homeAddress', 'homeAddress.zipCode']
            ```
        """
        case = default(case, Case.SNAKE)

        SchemaError.raise_if_not_in(
            case,
            list(Case),
        )

        self.root.normalize_field_names(Case(case))
        return self

    def sort(self) -> Schema:
        """
        Sorts the properties by name, ignoring case, at every level.

        Examples:

            ```python
            list(Schema(name="users").string("name").string("Age").sort().find_all_fields())
            # ['Age', 'name']
            ```
        """
        self.root.sort()
        return self

    def evolve(
        self,
        observed: Schema,
        allow_numeric_promotion: bool = None,
        keep_observed_order: bool = None,
    ) -> Schema:
        """
        Evolves this contract schema with an observed schema, keeping
        backward compatibility. With `allow_numeric_promotion`, integers,
        floating point numbers and decimals also take a larger observed type.
        With `keep_observed_order`, properties follow the order of the
        observed schema. See `BackwardCompatibleEvolution`.

        Examples:

            ```python
            contract = Schema(name="users").integer("id", required=True)
            observed = Schema(name="users").integer("id").string("email")

            contract.evolve(observed)
            list(contract.find_all_fields())
            # ['id', 'email']

            contract["email"].required
            # False
            ```
        """
        return BackwardCompatibleEvolution(
            allow_numeric_promotion=allow_numeric_promotion,
            keep_observed_order=keep_observed_order,
        ).merge(self, observed)

    def document_from(self, contract: Schema) -> Schema:
        """
        Copies documentation from a contract schema into this observed schema,
        without touching structure or types. See `DocumentationMerge`.

        Examples:

            ```python
            contract = Schema(name="users").integer("id", description="Unique user id.")
            observed = Schema.from_spark(spark_df.schema.jsonValue())

            observed.document_from(contract)
            observed["id"].description
            # 'Unique user id.'
            ```
        """
        return DocumentationMerge().merge(self, contract)

    def add(
        self, path: str | Iterable[str], logical_type: LogicalType | str, **attributes
    ) -> Schema:
        """
        Adds a property at the given path. Extra arguments set attributes of
        the property, such as its description.

        The parent must already exist and be composite. Shortcuts such as
        `string` or `integer` pass the logical type for you.

        Examples:

            ```python
            schema.add("id", "integer", primaryKey=True)
            schema.add("profile", LogicalType.OBJECT)
            schema.add("profile.bio", "string", description="Free text.")

            schema.string("email", required=True, classification="pii")
            ```
        """
        path = PropertyPath(path)
        new_property = SchemaProperty(name=path.name, logicalType=str(logical_type), **attributes)

        parent = self[path.parents] if path.parents else self.root
        parent.add(new_property)
        return self

    def add_property(self, path: str | Iterable[str], property: SchemaProperty) -> Schema:
        """
        Adds the property at the given path, which names it. Parents that do
        not exist yet are created as objects, so "address.street" also adds
        the object "address". A parent followed by "[]" is created as an array
        of objects, and by "[N]" as an array of at most N items, such as in
        "friends[10].name". A last name followed by "[]" or "[N]" adds an array
        of the property type, such as "tags[]" in `string("tags[]")`. A parent
        that already exists must be composite.

        Examples:

            ```python
            schema.add_property("age", SchemaProperty.of_int32(required=True))

            schema.add_property("address.street", SchemaProperty.of_string())
            schema["address"].logicalType
            # 'object'
            ```
        """
        path = PropertyPath(path)
        property.name = path.name

        parent = self.root

        for index, name in enumerate(path.parents):
            child = parent.child(name)

            if child is None and path.is_array(index):
                child = SchemaProperty.of_array(
                    LogicalType.OBJECT,
                    name=name,
                    maxItems=path.max_items(index),
                )
                parent.add(child)

            if child is None:
                child = SchemaProperty.of_object(name=name)
                parent.add(child)

            parent = child

        parent.add(
            SchemaProperty.of_array(
                property.logicalType,
                name=path.name,
                maxItems=path.max_items(len(path) - 1),
            )
            if path.is_array(len(path) - 1)
            else property
        )
        return self

    def remove(self, path: str | Iterable[str]) -> Schema:
        """
        Removes the property at the given path.

        Raises PropertyNotFoundError when there is no such property.

        Examples:

            ```python
            schema.remove("profile.bio").remove("email")
            ```
        """
        path = PropertyPath(path)

        parent = self[path.parents] if path.parents else self.root
        parent.remove(path.name)
        return self

    def rename_property(self, path: str | Iterable[str], new_name: str) -> Schema:
        """
        Renames the property at the given path. Its type, documentation and
        nested properties stay the same.

        Raises PropertyNotFoundError when there is no such property, and
        SchemaError when the new name is empty or a sibling already has it.

        Examples:

            ```python
            schema.rename_property("email", "email_address")
            schema.rename_property("profile.bio", "biography")

            schema.rename_property("id", "email_address")
            # SchemaError: Duplicate property `email_address`
            ```
        """
        path = PropertyPath(path)

        parent = self[path.parents] if path.parents else self.root
        property = self[path]
        sibling = parent.child(new_name)

        SchemaError.raise_if(
            not new_name,
            "Every nested property must have a name",
        ).raise_if(
            sibling is not None and sibling is not property,
            f"Duplicate property `{new_name}`",
        )

        property.rename(new_name)
        return self

    def summary(self) -> dict[str, Any]:
        """
        What the properties are, by their full path.

        Has the number of properties in `fields`, and the paths of the primary
        key, partition and required properties in `primary_keys`, `partitions`
        and `required`. Each classification found in the schema, such as "pii",
        is a key of its own with the paths that have it.

        Examples:

            ```python
            schema = (
                Schema(name="users")
                .integer("id", primaryKey=True, required=True)
                .string("email", classification="pii")
            )

            schema.summary()
            # {
            #     "fields": 2,
            #     "primary_keys": ["id"],
            #     "partitions": [],
            #     "required": ["id"],
            #     "pii": ["email"],
            # }
            ```
        """
        properties = self.find_all_fields()
        classifications: dict[str, list[str]] = {}

        for path, property in properties.items():
            if property.classification is not None:
                classifications.setdefault(property.classification, []).append(path)

        return {
            "fields": len(properties),
            "primary_keys": list(self.find_primary_keys()),
            "partitions": list(self.find_partition_columns()),
            "required": list(self.find_required_fields()),
            **classifications,
        }

    def show_summary(self, theme: str = None) -> None:
        """
        Prints the summary of this schema as colored YAML.

        The theme is the name of any Pygments style, such as "dracula" or
        "nord". It is "solarized-dark" by default.

        Raises SchemaError if the theme does not exist.

        Examples:

            ```python
            schema.show_summary()
            schema.show_summary("dracula")
            ```
        """
        theme = default(theme, DEFAULT_THEME)

        SchemaError.raise_if_not_in(
            theme,
            [*RICH_SYNTAX_THEMES, *get_all_styles()],
        )

        yaml = Syntax(
            dump_yaml(self.summary()),
            SchemaYamlLexer(),
            theme=theme,
            background_color=TERMINAL_BACKGROUND,
        )
        Console().print(yaml)

    def string(
        self,
        path: str | Iterable[str],
        *,
        minLength: int = None,
        maxLength: int = None,
        pattern: str = None,
        format: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_string(
            minLength=minLength,
            maxLength=maxLength,
            pattern=pattern,
            format=format,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def integer(
        self,
        path: str | Iterable[str],
        *,
        format: IntegerFormat | str = None,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_integer(
            format=format,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def number(
        self,
        path: str | Iterable[str],
        *,
        format: NumberFormat | str = None,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_number(
            format=format,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def boolean(
        self,
        path: str | Iterable[str],
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_boolean(
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def date(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_date(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def timestamp(
        self,
        path: str | Iterable[str],
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_timestamp(
            timeUnit,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def time(
        self,
        path: str | Iterable[str],
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_time(
            timeUnit,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def time_millis(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_time_millis(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def time_micros(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_time_micros(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def time_nanos(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_time_nanos(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def timestamp_millis(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_timestamp_millis(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def timestamp_micros(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_timestamp_micros(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def timestamp_nanos(
        self,
        path: str | Iterable[str],
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        defaultTimezone: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_timestamp_nanos(
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            defaultTimezone=defaultTimezone,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def timestamp_ntz(
        self,
        path: str | Iterable[str],
        timeUnit: TiozinTimeUnit | str = None,
        *,
        format: str = None,
        minimum: str = None,
        maximum: str = None,
        exclusiveMinimum: str = None,
        exclusiveMaximum: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_timestamp_ntz(
            timeUnit,
            format=format,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def int8(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_int8(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def int16(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_int16(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def int32(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_int32(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def int64(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_int64(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def int128(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_int128(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uint8(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uint8(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uint16(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uint16(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uint32(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uint32(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uint64(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uint64(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uint128(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uint128(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def float32(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_float32(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def float64(
        self,
        path: str | Iterable[str],
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_float64(
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def decimal(
        self,
        path: str | Iterable[str],
        precision: int,
        scale: int = None,
        *,
        multipleOf: int | float = None,
        minimum: int | float = None,
        maximum: int | float = None,
        exclusiveMinimum: int | float = None,
        exclusiveMaximum: int | float = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_decimal(
            precision,
            scale,
            multipleOf=multipleOf,
            minimum=minimum,
            maximum=maximum,
            exclusiveMinimum=exclusiveMinimum,
            exclusiveMaximum=exclusiveMaximum,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def uuid(
        self,
        path: str | Iterable[str],
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_uuid(
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def varchar(
        self,
        path: str | Iterable[str],
        length: int = None,
        *,
        minLength: int = None,
        pattern: str = None,
        format: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_varchar(
            length,
            minLength=minLength,
            pattern=pattern,
            format=format,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def char(
        self,
        path: str | Iterable[str],
        length: int = None,
        *,
        pattern: str = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        if length not in (None, 1):
            warnings.warn(
                "`length` of `char` is deprecated and will be removed in the next major "
                "version: a char always has length 1. Use `string` or `varchar` instead.",
                DeprecationWarning,
                stacklevel=2,
            )

        p = SchemaProperty.of_char(
            pattern=pattern,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        ).with_options(minLength=length, maxLength=length)
        return self.add_property(path, p)

    def binary(
        self,
        path: str | Iterable[str],
        *,
        minLength: int = None,
        maxLength: int = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_binary(
            minLength=minLength,
            maxLength=maxLength,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def fixed(
        self,
        path: str | Iterable[str],
        size: int,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_fixed(
            size,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def vector(
        self,
        path: str | Iterable[str],
        of: VectorElementType | str = None,
        dimensions: int = None,
        *,
        distanceMetric: DistanceMetric | str = None,
        embeddingModel: str = None,
        embeddingModelVersion: str = None,
        normalized: bool = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        """
        Adds a vector of `dimensions` elements of the `of` type, float32 by
        default. The dimensions are required.

        Examples:

            ```python
            schema.vector("embedding", of="bfloat16", dimensions=1536)
            ```
        """
        p = SchemaProperty.of_vector(
            of,
            dimensions,
            distanceMetric=distanceMetric,
            embeddingModel=embeddingModel,
            embeddingModelVersion=embeddingModelVersion,
            normalized=normalized,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def object(
        self,
        path: str | Iterable[str],
        *,
        minProperties: int = None,
        maxProperties: int = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_object(
            minProperties=minProperties,
            maxProperties=maxProperties,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def array(
        self,
        path: str | Iterable[str],
        of: LogicalType | str,
        *,
        minItems: int = None,
        maxItems: int = None,
        uniqueItems: bool = None,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        """
        Adds an array whose elements have the given logical type. Add
        properties to an array of objects through the array path.

        Examples:

            ```python
            schema.array("tags", of="string")

            schema.array("friends", of="object")
            schema.string("friends.name")
            ```
        """
        p = SchemaProperty.of_array(
            of,
            minItems=minItems,
            maxItems=maxItems,
            uniqueItems=uniqueItems,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    def map(
        self,
        path: str | Iterable[str],
        value: LogicalType | str,
        key: LogicalType | str = None,
        *,
        logicalTypeOptions: LogicalTypeOptions | dict[str, Any] = None,
        **attributes: Unpack[BasePropertyKwargs],
    ) -> Schema:
        p = SchemaProperty.of_map(
            value,
            key,
            logicalTypeOptions=logicalTypeOptions,
            **attributes,
        )
        return self.add_property(path, p)

    @pyd.field_validator("properties")
    @classmethod
    def has_unique_names(
        cls, properties: list[SchemaProperty] | None
    ) -> list[SchemaProperty] | None:
        """
        Raises SchemaError when a property has no name or shares its name
        with a sibling. Names are case-sensitive, so "id" and "ID" are
        different properties.

        Examples:

            ```python
            Schema(name="users").string("id").string("id")
            # SchemaError: Duplicate property `id`
            ```
        """
        return SchemaProperty.has_unique_names(properties)

    @pyd.field_validator("relationships")
    @classmethod
    def has_relationships_with_source(
        cls, relationships: list[Relationship] | None
    ) -> list[Relationship] | None:
        """
        Raises SchemaError when a relationship does not name its source.

        Examples:

            ```python
            Schema(
                name="orders",
                relationships=[
                    Relationship(**{"from": "orders.customer_id", "to": "customers.id"}),
                ],
            )

            Schema(name="orders", relationships=[Relationship(to="customers.id")])
            # SchemaError: A schema relationship needs both `from` and `to`
            ```
        """
        for relationship in relationships or []:
            SchemaError.raise_if(
                relationship.from_ is None,
                "A schema relationship needs both `from` and `to`",
            )

        return relationships

    def __getitem__(self, path: str | Iterable[str]) -> SchemaProperty:
        return self.root[path]

    def __contains__(self, path: str | Iterable[str]) -> bool:
        return path in self.root

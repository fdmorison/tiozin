# How to Use Schemas in Jobs

This guide covers storing schemas in a registry and attaching them to the steps of a job. The schema attached to a step is available to plugin code and is included in the step's lineage event.

The starting point is the built-in file-backed registry and the shape of a schema file. Tiozin adopts the [Open Data Contract Standard (ODCS) v3.2.0](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) schema object as its canonical schema format. After that come the `schema_subject` field on a step, the `auto` subject derived from the job taxonomy, version pinning, and reading the resolved schema from plugin code. The sections that follow cover working with a `Schema` in Python: converting it to Spark or Avro, building it in code, and evolving it with the schema observed in the data.

Reading time: about 8 minutes.

[Registries](../concepts/registries.md) covers what a registry is, how `failfast` behaves, and how one is declared in `tiozin.yaml`. This guide assumes it.

## The basics

Tiozin ships `FileSchemaRegistry` as the built-in implementation, which uses a filesystem directory as the registry backend. Other implementations can be created for other backends (Confluent Schema Registry, AWS Glue, a REST API), as long as they extend `SchemaRegistry` and belong to a registered Tiozin Family.

Configure it in `tiozin.yaml` by pointing `location` at a folder of YAML schema files:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
```

Each file in that folder is a schema. The filename (without `.yaml`) is its subject:

```text
examples/schemas/
  acme.latam.ecommerce.sales.raw.storefront.orders.yaml
  acme.latam.ecommerce.sales.raw.storefront.customers.yaml
```

Each file holds a schema object, not a full data contract. The abstraction here is a schema registry, not a contract registry.

A schema file describes the fields of a dataset following the [ODCS schema object spec](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/):

```yaml
name: customers
physicalName: customers
physicalType: table
description: Raw customer master data.

properties:
  - name: id
    logicalType: integer
    physicalType: integer
    required: true
    primaryKey: true

  - name: email
    logicalType: string
    physicalType: varchar
    required: true
```

Keys that are not part of the ODCS schema object are rejected when the file loads, so a misspelled key fails instead of being silently ignored. Extra metadata belongs in `customProperties`.

## Attach a schema to a step

`schema_subject` identifies the schema of the data produced by the step. Add it to any Input, Transform, or Output in your job YAML:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    path: examples/data/ecommerce/customers.csv
    format: csv
    schema_subject: acme.latam.ecommerce.sales.raw.storefront.customers
```

When the step runs, the framework fetches the schema from the registry and makes it available as `context.output_schema`. It is also included in the lineage event, so the dataset fields appear in any OpenLineage-compatible backend such as Marquez. See [How to Configure OpenLineage](openlineage.md).

If the subject is not found and `failfast` is `false` (the default), execution continues without a schema. With `failfast: true`, the registry raises `SchemaNotFoundError` and the step fails.

## Use "auto" to keep subjects consistent across your platform

The `"auto"` subject resolves to the default subject template:

```text
{{org}}.{{region}}.{{domain}}.{{subdomain}}.{{layer}}.{{product}}.{{model}}
```

For a job with `org=acme`, `region=latam`, `domain=ecommerce`, `subdomain=sales`, `layer=raw`, `product=storefront`, `model=customers`, `"auto"` resolves to:

```text
acme.latam.ecommerce.sales.raw.storefront.customers
```

The `"auto"` subject may be used in Inputs, Transforms, and Outputs:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    path: examples/data/ecommerce/customers.csv
    format: csv
    schema_subject: auto

transforms:
  - kind: DuckdbSqlTransform
    name: add_metadata
    query: "SELECT * FROM @data"
    schema_subject: auto

outputs:
  - kind: DuckdbFileOutput
    name: save_customers
    path: .output/lake/customers
    format: parquet
    schema_subject: auto
```

Use `auto` when your schema subjects follow the same taxonomy as the job.

## Pin a specific version

Set `schema_version` on the step to request a specific version:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    schema_subject: auto
    schema_version: "2"
```

When omitted, the registry uses the `default_version` (default: `latest`). `FileSchemaRegistry` ignores the version field since each file contains a single schema. Other backends (Confluent Schema Registry, for example) use it to select the right version.

## Customize the subject template and default version

If your project uses a different subject naming convention or version default, configure them in `tiozin.yaml`:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    subject_template: "{{domain}}.{{layer}}.{{product}}.{{model}}"
    default_version: "2"
```

With that template, `"auto"` resolves to `ecommerce.raw.storefront.customers` instead. Any Jinja variable available in job templates (`org`, `region`, `domain`, `subdomain`, `layer`, `product`, `model`) works here.

You can also use a custom template directly on a step instead of `"auto"`:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    schema_subject: "{{domain}}.{{product}}.{{model}}"
```

The subject is rendered using the active job context before the registry lookup.

## Access the schema in plugin code

When a step has `schema_subject`, the resolved schema is available as `self.context.output_schema` during `read()`, `transform()`, or `write()`:

```python
from pyspark.sql import DataFrame

from tiozin import Schema, Transform


class SelectSchemaColumns(Transform[DataFrame]):
    def transform(self, data: DataFrame) -> DataFrame:
        schema: Schema | None = self.context.output_schema
        if schema is None:
            return data
        return data.select([field.name for field in schema.properties])
```

You can also look up any schema directly from the registry using an explicit subject:

```python
schema = self.context.registries.schema.get("acme.latam.ecommerce.sales.raw.storefront.customers")
```

Or using `"auto"` to resolve from the active job context:

```python
schema = self.context.registries.schema.get("auto")
```

## Convert a Schema to Spark or Avro

A `Schema` converts to the [Apache Spark](https://spark.apache.org/docs/latest/) and [Apache Avro](https://avro.apache.org/docs/) schema formats and back. Every conversion works with the JSON form of the format. `to_spark()` and `to_avro()` return a dict, and `from_spark()` and `from_avro()` accept a dict or a JSON string:

```python
from pyspark.sql.types import StructType

from tiozin import Schema

spark_schema = StructType.fromJson(schema.to_spark())
avro_schema = schema.to_avro()

observed = Schema.from_spark(data.schema.jsonValue())
```

`to_spark()` returns a dict, not a `StructType`. Pass the dict to `StructType.fromJson()` when Spark needs the type itself.

Attributes that the target format cannot express travel inside the converted document, so converting that document back to a `Schema` restores them. Spark keeps schema-level attributes, such as the name, under a `metadata` key that `StructType.fromJson()` drops.

A `time` property needs one extra decision. No single Spark type reads a time from every source, so the `time_type` argument of `to_spark()` picks the Spark type a `time` property becomes. It changes nothing else in the conversion:

```python
schema.to_spark(time_type="time")
```

Each value works for a different kind of source:

| `time_type` | Spark type | Works for |
|---|---|---|
| `"timestamp_ntz"` (default) | `timestamp_ntz` | [JDBC](https://spark.apache.org/docs/latest/sql-data-sources-jdbc.html) sources on Spark 3.5 and 4.1 |
| `"time"` | `time(3)` or `time(6)` | [Parquet](https://parquet.apache.org/docs/) `TIME` columns on Spark 4.1, with `spark.sql.timeType.enabled=true` |
| `"long"` | `long` | Parquet `TIME` columns on Spark 3.5 and 4.1, read as the raw number of units since midnight |
| `"string"` | `string` | JDBC sources on Spark 3.5 and 4.1, read as text such as `12:34:56` |

Each type fails on the sources missing from its row. For example, `"time"` and `"long"` fail over JDBC, while `"timestamp_ntz"` and `"string"` fail on a Parquet `TIME` column. Any other value raises `SchemaError`.

Spark has the `time` type from Spark 4.1 on. Its precision follows the property's `timeUnit`: `time(3)` for milliseconds (`millis`), and `time(6)` for microseconds (`micros`, the default unit) and nanoseconds (`nanos`).

The field metadata keeps whatever the Spark type cannot express, such as the `time` logical type behind a `timestamp_ntz`, `long`, or `string` field. `Schema.from_spark()` reads that field back as a time. Over JDBC, the date part of a `timestamp_ntz` value depends on the driver.

Spark times and timestamps stop at microseconds. With `"time"` or `"timestamp_ntz"`, a time in `nanos` gets microsecond precision, and Tiozin logs a warning that Spark truncates the values when it reads the data. With `"long"` and `"string"`, no warning is logged.

Each shortcut also has a generic equivalent. `to_format()` and `from_format()` take the format name, `"spark"` or `"avro"`, as their first argument, followed by the same arguments as the shortcut. Any other format name raises `SchemaError`:

```python
schema.to_format("avro")["type"]
# → 'record'

Schema.from_format("avro", '{"type": "record", "name": "users", "fields": []}')
```

## Build a Schema in Code

Each builder method adds one property and returns the schema, so the calls chain. A dotted path such as `address.city` adds a nested property:

```python
from tiozin import Schema

schema = (
    Schema(name="customers")
    .integer("id", required=True, primaryKey=True)
    .string("email", classification="pii")
    .string("address.city")
    .array("tags", of="string")
)

list(schema.flatten())
# → ['id', 'email', 'address', 'address.city', 'tags']

schema["address.city"].logicalType
# → 'string'
```

Keyword arguments set ODCS attributes on the new property, such as `required` or `description`. The builders are `string`, `integer`, `number`, `boolean`, `date`, `timestamp`, `time`, `object`, `array`, `map`, and `vector`. `add()` accepts any logical type as its second argument, and `remove()` drops the property at a path.

Parents that do not exist yet are created as objects. Adding `address.street` to an empty schema also adds the object `address`:

```python
schema = Schema(name="users").string("address.street")

list(schema.flatten())
# → ['address', 'address.street']

schema["address"].logicalType
# → 'object'
```

A parent created this way has no attributes of its own. To give it some, such as `required`, declare it with `object()` before its nested properties:

```python
Schema(name="users").object("address", required=True).string("address.street")
```

A parent followed by `[]` is created as an array of objects instead, and one followed by `[N]` as an array of at most N items:

```python
schema = Schema(name="users").string("friends[10].name")

list(schema.flatten())
# → ['friends', 'friends.name']

schema["friends"].logicalType
# → 'array'

schema["friends"].logicalTypeOptions.maxItems
# → 10
```

A last name followed by `[]` or `[N]` adds an array of the property type. `string("tags[]")` adds `tags` as an array of strings, and `int32("scores[3]")` adds `scores` as an array of integers of at most 3 items:

```python
schema = Schema(name="users").string("tags[]")

schema["tags"].logicalType
# → 'array'

schema["tags"].items.logicalType
# → 'string'
```

The brackets only matter when the parent does not exist yet, since a parent that already exists is reused as it is. That parent must be able to hold nested properties, as an object or an array of objects does. Adding `name.first` under a `string` property raises `SchemaError`.

`rename_property()` gives the property at a path a new name and keeps its type, documentation, and nested properties. A path that does not exist raises `PropertyNotFoundError`. An empty name, or one a sibling already has, raises `SchemaError`, and names are case sensitive:

```python
schema.rename_property("email", "email_address").rename_property("address.city", "town")

list(schema.flatten())
# → ['id', 'email_address', 'address', 'address.town', 'tags']

schema.rename_property("id", "email_address")
# → SchemaError: Duplicate property `email_address`
```

Some types need a logical type plus an option or attribute, such as a 32-bit integer or a timestamp without timezone. Shortcut builders add both in one call:

| Shortcut | Adds |
|---|---|
| `int8`, `int16`, `int32`, `int64`, `int128` | `integer` with the `format` option `i8`, `i16`, `i32`, `i64`, or `i128` |
| `uint8`, `uint16`, `uint32`, `uint64`, `uint128` | `integer` with the unsigned `format` option `u8`, `u16`, `u32`, `u64`, or `u128` |
| `float32`, `float64` | `number` with the `format` option `f32` or `f64` |
| `decimal(path, precision, scale=None)` | `number` with `precision` and `scale` |
| `uuid` | `string` with the `format` option `uuid` |
| `varchar(path, length=None)` | `string` with the `maxLength` option set to `length` |
| `char(path)` | `string` with the `minLength` and `maxLength` options, both set to 1 |
| `binary` | `string` with `binary: true`, for raw bytes |
| `fixed(path, size)` | `binary` with `typeSize`, the size in bytes |
| `time_millis`, `time_micros`, `time_nanos` | `time` with `timeUnit` set to `millis`, `micros`, or `nanos` |
| `timestamp_millis`, `timestamp_micros`, `timestamp_nanos` | `timestamp` with `timeUnit` set to `millis`, `micros`, or `nanos` |
| `timestamp_ntz` | `timestamp` with the `timezone` option set to `false` |

Options such as `format` land in `logicalTypeOptions`, and attributes such as `precision` land in `customProperties`:

```python
schema = (
    Schema(name="orders")
    .uuid("id", required=True, primaryKey=True)
    .int32("quantity")
    .decimal("total", precision=10, scale=2)
    .timestamp_ntz("created_at")
)
print(schema.to_yaml())
```

```yaml
name: orders
properties:
- name: id
  logicalType: string
  logicalTypeOptions:
    format: uuid
  required: true
  primaryKey: true
- name: quantity
  logicalType: integer
  logicalTypeOptions:
    format: i32
- name: total
  logicalType: number
  customProperties:
  - property: precision
    value: 10
  - property: scale
    value: 2
- name: created_at
  logicalType: timestamp
  logicalTypeOptions:
    timezone: false
```

A `decimal` without `scale` has no digits after the point. A `varchar` without `length` is a plain `string` with no length limit.

A `char` always holds one character. `char` still accepts another `length` and emits a `DeprecationWarning`, but that argument goes away in the next major version. For longer text, use `string` or `varchar` instead.

A `vector` takes its element type in `of`, which accepts `bfloat16`, `binary`, `float16`, `float32`, `float64`, `int8`, or `uint8`. Without `of`, the element type is `float32`, the ODCS default. The `elementType` option is always written, so the schema states the element type even when `of` is left out.

`dimensions` sets the number of elements in the vector. ODCS requires it, so every vector needs `dimensions` of at least 1. A missing or invalid `dimensions`, or an unknown `of`, raises `SchemaError`:

```python
schema = (
    Schema(name="documents")
    .vector("embedding", of="bfloat16", dimensions=1536)
    .vector("title_embedding", dimensions=768)
)
print(schema.to_yaml())
```

```yaml
name: documents
properties:
- name: embedding
  logicalType: vector
  logicalTypeOptions:
    dimensions: 1536
    elementType: bfloat16
- name: title_embedding
  logicalType: vector
  logicalTypeOptions:
    dimensions: 768
    elementType: float32
```

The plain builders already have defaults. Spark and Avro conversions treat an `integer` as 32-bit, a `number` as a 32-bit float, and `time` and `timestamp` in microseconds, and a timestamp carries its timezone. `int32`, `float32`, `time_micros`, and `timestamp_micros` write those defaults into the schema explicitly.

Builders also take the options of their type as keyword arguments, using the ODCS option names:

- `integer`, `number`, and their shortcuts: `multipleOf`, `minimum`, `maximum`, `exclusiveMinimum`, and `exclusiveMaximum`.
- `string`: `minLength`, `maxLength`, `pattern`, and `format`.
- `date`, `time`, and `timestamp`: `format`, `minimum`, `maximum`, `exclusiveMinimum`, and `exclusiveMaximum`, plus `defaultTimezone` on `timestamp`.
- `array`: `minItems`, `maxItems`, and `uniqueItems`.
- `object`: `minProperties` and `maxProperties`.
- `vector`: `distanceMetric`, `embeddingModel`, `embeddingModelVersion`, and `normalized`.

Each option lands in `logicalTypeOptions`:

```python
schema = (
    Schema(name="people")
    .int8("age", minimum=0, maximum=120)
    .string("code", maxLength=10, pattern="^[A-Z]+$")
)
print(schema.to_yaml())
```

```yaml
name: people
properties:
- name: age
  logicalType: integer
  logicalTypeOptions:
    format: i8
    minimum: 0
    maximum: 120
- name: code
  logicalType: string
  logicalTypeOptions:
    maxLength: 10
    pattern: ^[A-Z]+$
```

Shortcuts accept the same keyword attributes as the other builders, and the options that apply to them, such as `minimum` on `int8` or `minLength` on `varchar`. Builders still accept a `logicalTypeOptions` dict, and merge it with the options given as keyword arguments. If both set the same option, the keyword argument wins. The options a shortcut implies, such as the `i8` format of `int8`, win over both. So `int8("a", minimum=1, logicalTypeOptions={"minimum": 5, "maximum": 9})` ends with `minimum: 1` and `maximum: 9`.

A few operations reshape the whole schema. `normalize_field_names()` renames every property to snake case by default, or to another case such as `"camel"`, and `sort()` orders properties by name at every level:

```python
schema = Schema(name="users").string("First Name").object("Home Address")
schema.string("Home Address.Zip Code")

list(schema.normalize_field_names().flatten())
# → ['first_name', 'home_address', 'home_address.zip_code']
```

Every operation in this section changes the schema in place and returns it. Call `clone()` first to keep the original.

`show()` prints the schema as colored YAML. A property has it too, and prints only itself, nested properties included:

```python
schema["home_address"].show()
```

```yaml
name: home_address
logicalType: object
properties:
- name: zip_code
  logicalType: string
```

The colors come from the `solarized-dark` theme by default. Any [Pygments style](https://pygments.org/styles/) works as a theme, such as `"dracula"` or `"nord"`, and an unknown name raises `SchemaError`:

```python
schema["home_address.zip_code"].show("dracula")
```

### Set the Logical Type of a Property

`to_type()` gives a property that already exists a new logical type, without checking whether the old one is compatible. It accepts any logical type or any shortcut name from the table above. It changes the property in place and returns the property:

```python
schema = (
    Schema(name="orders")
    .string("id", description="Order id", required=True)
    .float32("total")
)

schema["id"].to_type("int64")
schema["total"].to_type("decimal", precision=10, scale=2)
print(schema.to_yaml())
```

```yaml
name: orders
properties:
- name: id
  logicalType: integer
  description: Order id
  logicalTypeOptions:
    format: i64
  required: true
- name: total
  logicalType: number
  customProperties:
  - property: precision
    value: 10
  - property: scale
    value: 2
```

The new logical type replaces everything that belonged to the old one: the physical type, the type options, attributes such as `precision` or `timeUnit`, nested properties, the default value, and custom properties that carry a vendor, such as Avro's `avro.java.string`. That is why `total` lost its `f32` format. Documentation and constraints such as `required` stay, as `id` shows. The type name and namespace (`typeName` and `namespace`) stay too, and so do custom properties without a vendor.

Each logical type writes its defaults into the schema. An `integer` gets the `i32` format and a `number` gets `f32`. A `time` or `timestamp` gets the `micros` unit, and so does a `timestamp_ntz`. A `timestamp` also gets `timezone: true`. A `vector` gets the `float32` element type, but it still needs `dimensions`. An `object` starts with no nested properties.

Some types take keyword arguments:

- `precision` and `scale` for a `decimal`, 10 and 0 when not given. A `number` with `precision` or `scale` also becomes a decimal, so `to_type("number", scale=2)` gives a decimal with precision 10 and scale 2. The precision must be at least 1 and the scale at least 0.
- `length` for a `varchar`, its maximum length, at least 1. Without it, the `varchar` has no length limit. A `char` always has length 1.
- `size` for a `fixed`, at least 1. It has no default, so a `fixed` always needs it.
- `time_unit` for a `time`, `timestamp`, or `timestamp_ntz`, such as `to_type("timestamp_ntz", time_unit="millis")`. It accepts `millis`, `micros`, or `nanos`, and defaults to `micros`.
- `of` for the item type of an `array`, and `key` and `value` for the key and value types of a `map`. All three accept the same type names as `to_type()` and default to `string`.
- `of` and `dimensions` for a `vector`, such as `to_type("vector", of="float16", dimensions=768)`. They accept the same values as the `vector` builder. `of` defaults to `float32`. `dimensions` has no default, so a `vector` always needs it.

An unknown type name raises `SchemaError`, and so does an argument with an invalid value, such as `to_type("decimal", precision=0)` or `to_type("fixed")`. In both cases the property stays unchanged. An argument that does not apply to the type raises `TypeError`, such as `to_type("int32", length=5)`.

Each type also has its own method, named after it with a `to_` prefix, such as `to_int64()`, `to_decimal(precision, scale)`, `to_array(of)`, or `to_vector(of, dimensions)`. `to_type()` calls these methods.

### Search for Properties

Five utility methods search the schema for properties. Like `flatten()`, each one returns a dict keyed by full path, nested properties included, and leaves the schema unchanged:

- `find_primary_keys()` returns the properties with `primaryKey` set, in the order of their `primaryKeyPosition`. Properties without a position come last, in schema order.
- `find_partition_columns()` returns the properties with `partitioned` set, in the order of their `partitionKeyPosition`. Properties without a position come last, in schema order.
- `find_fields_classified_as(classification)` returns the properties whose `classification` equals the given value exactly, such as `"pii"`.
- `find_required_fields()` returns the properties with `required` set, in schema order.
- `find_undocumented_fields()` returns the properties without a description, in schema order. A blank description counts as no description.

```python
schema = (
    Schema(name="orders")
    .integer("order_id", required=True, primaryKey=True, primaryKeyPosition=2)
    .string("tenant_id", required=True, primaryKey=True, primaryKeyPosition=1)
    .date("order_date", partitioned=True)
    .object("customer", description="Who placed the order.")
    .string("customer.email", required=True, classification="pii")
    .string("customer.phone", classification="pii")
)

list(schema.find_primary_keys())
# → ['tenant_id', 'order_id']

list(schema.find_partition_columns())
# → ['order_date']

list(schema.find_fields_classified_as("pii"))
# → ['customer.email', 'customer.phone']

list(schema.find_required_fields())
# → ['order_id', 'tenant_id', 'customer.email']

list(schema.find_undocumented_fields())
# → ['order_id', 'tenant_id', 'order_date', 'customer.email', 'customer.phone']
```

`summary()` gathers what the first four methods find into a single dict, naming each property by its full path. `fields` counts every property, nested ones and object parents included. `primary_keys`, `partitions`, and `required` list the paths of the primary key, partition, and required properties. Each classification found in the schema, such as `"pii"`, gets a key of its own with the paths that have it:

```python
schema = (
    Schema(name="users")
    .integer("id", primaryKey=True, required=True)
    .string("email", classification="pii")
)

schema.summary()
# → {
#     "fields": 2,
#     "primary_keys": ["id"],
#     "partitions": [],
#     "required": ["id"],
#     "pii": ["email"],
# }
```

`summary()` returns the dict and prints nothing. To read the same summary in the terminal, call `show_summary()`. It prints the summary as colored YAML:

```python
schema.show_summary()
```

```yaml
fields: 2
primary_keys:
- id
partitions: []
required:
- id
pii:
- email
```

Like `show()`, it uses the `solarized-dark` theme by default and accepts any [Pygments style](https://pygments.org/styles/), such as `schema.show_summary("dracula")`. An unknown theme raises `SchemaError`.

## Evolve a Schema and Copy Its Documentation

`evolve()` merges an observed schema, such as one converted from the data, into a contract schema while keeping backward compatibility:

```python
contract = Schema(name="users").integer("id", required=True, primaryKey=True)
observed = Schema(name="users").integer("id").string("email", unique=True)

contract.evolve(observed)
print(contract.to_yaml())
```

```yaml
name: users
properties:
- name: id
  logicalType: integer
  required: true
  primaryKey: true
- name: email
  logicalType: string
  required: false
```

The same rules apply at every level of nesting, and names are case sensitive:

- A property in both schemas keeps the contract definition.
- A property only in the observed schema is added as optional, without key, uniqueness, or partitioning constraints.
- A property only in the contract is kept.

`document_from()` goes the other way. It copies documentation from the contract into the observed schema, without touching structure or types:

```python
contract = Schema(name="users", description="App users").integer("id", description="User id")
observed = Schema(name="users").integer("id").string("email")

observed.document_from(contract)
print(observed.to_yaml())
```

```yaml
name: users
description: App users
properties:
- name: id
  logicalType: integer
  description: User id
- name: email
  logicalType: string
```

Where the contract has documentation, it replaces the documentation of the observed schema, both on the schema itself and on every property with the same name. Documentation covers `description`, `businessName`, `tags`, `synonyms`, `authoritativeDefinitions`, `classification`, `examples`, and `criticalDataElement`.

## Show the schema at retrieval time

Set `show_schema: true` to print the resolved schema after every successful lookup:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    show_schema: true
```

The registry logs one line naming the schema and counting its properties. If the schema has no `name`, the line uses the subject instead:

```bash
2026-04-07T03:17:01.850593Z [info] [FileSchemaRegistry] 📄 `load_customers` received schema `customers` with 6 properties
```

Right after that line, the schema is printed to the terminal as colored YAML. It does not go through the logger:

```yaml
name: customers
physicalType: table
physicalName: customers
description: Raw customer master data ingested from source system.
properties:
- name: id
  logicalType: integer
  physicalType: integer
  description: Unique customer identifier
  required: true
  primaryKey: true
  primaryKeyPosition: 1
- name: name
  logicalType: string
  physicalType: varchar
  description: Full name of the customer
  required: true
# ...
```

Useful during development to confirm which schema is being picked up.

## Remote schema files

`FileSchemaRegistry` supports any location that `fsspec` can read:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: s3://my-bucket/schemas
```

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: https://schemas.internal.company.com/tiozin
```

Supported protocols: `s3://`, `gs://`, `az://`, `http://`, `https://`, `ftp://`, `sftp://`, and local paths.

## All parameters

| Property | Description | Example output |
|---|---|---|
| `kind` | Plugin class name | `tio_kernel:FileSchemaRegistry` |
| `location` | Root path or URI where schema files are stored | |
| `subject_template` | Jinja template used to resolve the subject when `"auto"` is used | `{{org}}.{{region}}.{{domain}}.{{subdomain}}.{{layer}}.{{product}}.{{model}}` |
| `default_version` | Schema version used when `schema_version` is not set on the step | `latest` |
| `show_schema` | Print the resolved schema after each successful lookup | `false` |
| `timeout` | Request timeout in seconds (for remote locations) | `3` |
| `readonly` | Reject write operations | `false` |
| `cache` | Cache retrieved schemas in memory | `false` |
| `failfast` | When `true`, raises when the schema is not found; when `false`, returns `None` | `false` |
| `name` | Display name for this registry instance | |
| `description` | Human-readable description | |

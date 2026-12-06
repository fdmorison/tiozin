# Schema API Reference

Every schema file loads into a `Schema` object, whose methods build, edit, search, and print the schema from code. This page lists those methods for plugin authors and other developers who handle a schema in their code, such as the schema a step reads from `self.context.output_schema`.

Each entry pairs a short description with the method signature and a minimal example. To learn the schema format step by step, start with [Schema Reference](index.md), and to convert a schema to Spark or Avro, see [Schema Conversions and Evolution](schema-conversions-and-evolution.md).

Every method that edits a schema changes it in place and returns it, so calls chain one after another. To keep the original, call [`clone()`](#clone) first. Every example on this page imports `Schema` from `tiozin`:

```python
from tiozin import Schema
```

## Methods at a Glance

Each method links to its full entry below.

**Schema Construction**

- [`Schema()`](#schema): creates a schema, with optional attributes such as its name.
- [`Schema.from_file()`](#schemafrom_file): loads a schema from a YAML or JSON file, local or remote.
- [`string()`, `integer()`, `number()`, `boolean()`, `date()`, `time()`, `timestamp()`, `object()`](#type-builders): each adds a property of its logical type.
- [`array()` and `map()`](#array-and-map): each adds an array or a map, along with the type of its items, keys, and values.
- [`vector()`](#vector): adds a vector, along with its element type and dimensions.
- [`add()`](#add): adds a property of any logical type.
- [`remove()`](#remove): removes the property at a path, together with its nested properties.
- [Dotted paths](#dotted-paths) and [missing parents](#create-missing-parents): how a path names a nested property, and how builders create missing parents as objects, or as arrays with `[]` and `[N]`.

**Type Shortcuts**

- [Shortcut builders](#use-shortcut-builders): each adds a property with a type detail already set, such as a size or a unit.
- [`int8()` to `uint128()`, `float32()`, `float64()`](#numeric-shortcuts): each adds an integer or a float of a given size.
- [`decimal()`](#decimal): adds a number with precision and scale.
- [`uuid()`, `varchar()`, `char()`](#string-shortcuts): each adds a string with a format or a length.
- [`binary()` and `fixed()`](#binary-and-fixed): each adds a string that holds raw bytes.
- [`time_millis()` to `timestamp_ntz()`](#temporal-shortcuts): each adds a time or a timestamp with a unit, or a timestamp without timezone.
- [Defaults when a type detail is missing](#defaults-when-a-type-detail-is-missing): the size, unit, and timezone that conversions assume when a property leaves them out.

**Property Operations**

- [`rename_property()`](#rename_property): renames a property, keeping its type and documentation.
- [`to_type()`](#to_type): gives a property a new logical type.
- [`to_*()` methods](#to_-methods), such as `to_int64()` or `to_decimal()`: one method per type name that `to_type()` accepts.

**Schema Inspection**

- [`schema[path]` and `path in schema`](#access-by-path): returns the property at a path, or tells whether it exists.
- [`show()`](#show): prints a schema or a property as colored YAML.
- [`normalize_field_names()`](#normalize_field_names): renames every property to one case, snake case by default.
- [`sort()`](#sort): orders properties by name at every level.
- [`clone()`](#clone): returns an independent copy of the schema, so edits to the copy leave the original unchanged.

**Field Discovery**

- [`find_primary_keys()`](#find_primary_keys): returns the primary key properties, in key order.
- [`find_partition_columns()`](#find_partition_columns): returns the partition properties, in key order.
- [`find_required_fields()`](#find_required_fields): returns the required properties.
- [`find_fields_classified_as()`](#find_fields_classified_as): returns the properties with a given classification.
- [`find_undocumented_fields()`](#find_undocumented_fields): returns the properties without a description.
- [`find_sensitive_candidates()`](#find_sensitive_candidates): returns the properties whose name suggests sensitive data, such as a password.
- [`find_pii_candidates()`](#find_pii_candidates): returns the properties whose name suggests personal data, such as an email.
- [`auto_classify()`](#auto_classify): classifies the properties by their names, as `sensitive` or `pii`.
- [`find_all_fields()`](#find_all_fields): returns every property, parents before their children.
- [`find()`](#find): returns the properties whose full path matches a glob pattern, or every property when the pattern is left out.

**Summary**

- [`summary()`](#summary): returns a dict with the field count, keys, partitions, required fields, and classifications.
- [`show_summary()`](#show_summary): prints that summary as colored YAML.

**Validation and Errors**

- [Errors by exception](#validation-and-errors): lists what raises `SchemaError`, `PropertyNotFoundError`, `ModelError`, and `TypeError`.

## Schema Construction

### Schema()

Creates a schema whose keyword arguments set the attributes of the [ODCS schema object](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/), such as `name`, `description`, `physicalName`, and `physicalType`. If `physicalType` is left out, the schema is a `table`.

```python
Schema(**attributes) -> Schema
```

```python
schema = Schema(name="customers", description="Customer master data.")

schema.physicalType
# → 'table'
```

Raises `ModelError` for an attribute that ODCS does not define.

### Schema.from_file()

Loads a schema from a YAML (`.yaml`, `.yml`) or JSON (`.json`) file. The path can be local or a URI that [fsspec](https://filesystem-spec.readthedocs.io/) handles, such as `s3://`, `gs://`, `az://`, `http://`, `https://`, `ftp://`, or `sftp://`, and any extra keyword arguments go to fsspec when it opens the file.

```python
Schema.from_file(path, **options) -> Schema
```

```python
schema = Schema.from_file("examples/schemas/tiozin.eu.ecommerce.sales.raw.storefront.customers.yaml")

schema.name
# → 'customers'
```

Raises `ModelError` when the file holds a key that ODCS does not define.

### Type Builders

Each builder adds one property of its logical type at a path and returns the schema. Every builder has the same signature:

```python
builder(path, <positional arguments>, *, <type options>, logicalTypeOptions=None, **attributes) -> Schema
```

| Builder | Positional arguments | Adds |
|---|---|---|
| `string` | `path` | `string` |
| `integer` | `path` | `integer` |
| `number` | `path` | `number` |
| `boolean` | `path` | `boolean` |
| `date` | `path` | `date` |
| `time` | `path`, `timeUnit=None` | `time` |
| `timestamp` | `path`, `timeUnit=None` | `timestamp` |
| `object` | `path` | `object` |
| `array` | `path`, `of` | `array`, see [array() and map()](#array-and-map) |
| `map` | `path`, `value`, `key=None` | `map`, see [array() and map()](#array-and-map) |
| `vector` | `path`, `of=None`, `dimensions=None` | `vector`, see [vector()](#vector) |

The builders take these parameters:

- **`path`:** where the property goes, such as `address.city`, written as [Dotted Paths](#dotted-paths) describes.
- **`timeUnit`:** the unit of a `time` or `timestamp`, one of `millis`, `micros`, or `nanos`. The builder writes it as the `timeUnit` custom property, and if it is left out, the property has no unit.
- **Type options:** the options of the logical type, such as `minimum` or `maxLength`.
- **`logicalTypeOptions`:** the same options, given as a dict instead.
- **`attributes`:** the ODCS attributes of the property: `id`, `physicalType`, `physicalName`, `description`, `businessName`, `deprecated`, `synonyms`, `authoritativeDefinitions`, `tags`, `customProperties`, `relationships`, `quality`, `required`, `unique`, `primaryKey`, `primaryKeyPosition`, `partitioned`, `partitionKeyPosition`, `semanticType`, `classification`, `criticalDataElement`, `encryptedName`, `transformSourceObjects`, `transformLogic`, `transformDescription`, `examples`, and `enum`, plus `typeName` and `namespace`.

```python
schema = (
    Schema(name="customers")
    .integer("id", required=True, primaryKey=True)
    .string("email", classification="pii")
    .string("address.city")
    .array("tags", of="string")
)

schema.show()
```

```yaml
name: customers
properties:
- name: id
  logicalType: integer
  required: true
  primaryKey: true
- name: email
  logicalType: string
  classification: pii
- name: address
  logicalType: object
  properties:
  - name: city
    logicalType: string
- name: tags
  logicalType: array
  items:
    logicalType: string
```

Raises `SchemaError` if a sibling already has the name, and `ModelError` for an attribute that ODCS does not define or an invalid `timeUnit`.

### array() and map()

`array()` adds an array whose items have the logical type in `of`, and `map()` adds a map whose values have the logical type in `value` and whose keys have the logical type in `key`, which defaults to `string`. Both take an ODCS logical type name, such as `string`, `integer`, or `object`. Nested properties of an array of objects go under the array path, such as `friends.name`.

```python
array(path, of, *, minItems=None, maxItems=None, uniqueItems=None, logicalTypeOptions=None, **attributes) -> Schema
map(path, value, key=None, *, logicalTypeOptions=None, **attributes) -> Schema
```

```python
schema = (
    Schema(name="users")
    .array("friends", of="object")
    .string("friends.name")
    .map("attributes", "integer")
)
schema.show()
```

```yaml
name: users
properties:
- name: friends
  logicalType: array
  items:
    logicalType: object
    properties:
    - name: name
      logicalType: string
- name: attributes
  logicalType: map
  map:
    key:
      logicalType: string
    value:
      logicalType: integer
```

Raises `ModelError` if `of`, `value`, or `key` is not an ODCS logical type, such as a shortcut name like `int32`.

### vector()

Adds a vector of `dimensions` elements of the `of` type. The element type can be `bfloat16`, `binary`, `float16`, `float32`, `float64`, `int8`, or `uint8`, and defaults to `float32`, the ODCS default. Either way, the builder writes the `elementType` option, so the schema always states the element type. Since ODCS requires `dimensions`, every vector needs `dimensions` of at least 1.

```python
vector(path, of=None, dimensions=None, *, distanceMetric=None, embeddingModel=None, embeddingModelVersion=None, normalized=None, logicalTypeOptions=None, **attributes) -> Schema
```

In this example, the second vector leaves out `of`, so it gets `float32`:

```python
schema = (
    Schema(name="documents")
    .vector("embedding", of="bfloat16", dimensions=1536)
    .vector("title_embedding", dimensions=768)
)
schema.show()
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

Raises `SchemaError` if `dimensions` is missing or less than 1, or if `of` names an unknown type.

### add()

Adds a property of any logical type, given as its second argument, while keyword arguments set attributes of the new property. Unlike the builders, `add()` needs the parent in the path to exist already and to hold nested properties, as an object or an array of objects can.

```python
add(path, logical_type, **attributes) -> Schema
```

```python
schema = Schema(name="users").add("id", "integer", primaryKey=True)
schema.add("profile", "object").add("profile.bio", "string", description="Free text.")
```

Raises `PropertyNotFoundError` if the parent does not exist, `SchemaError` if a sibling already has the name, and `ModelError` if the logical type is not an ODCS logical type.

### remove()

Removes the property at a path, together with its nested properties.

```python
remove(path) -> Schema
```

```python
schema.remove("profile.bio").remove("id")
```

Raises `PropertyNotFoundError` if the property does not exist.

### Dotted Paths

A dotted path joins the names of a property and its parents with dots, such as `address.city`. Names are case sensitive, and paths go through arrays and maps, so `friends.name` names the `name` property of the objects in the `friends` array.

For a name that contains a dot, give the path as a list of names:

```python
schema = (
    Schema(name="users")
    .object("address")
    .string(["address", "zip.code"])
)

schema[["address", "zip.code"]].name
# → 'zip.code'
```

Raises `SchemaError` for an empty name, such as in `a..b`, or a bracket that is not `[]` or `[N]` after a name, such as in `a[x].b`.

### Create Missing Parents

When a path names a parent that does not exist yet, the builder creates that parent as an object. For example, adding `address.street` to an empty schema also adds an `address` object:

```python
schema = (
    Schema(name="users")
    .string("address.street")
)

schema.show()
```

```yaml
name: users
properties:
- name: address
  logicalType: object
  properties:
  - name: street
    logicalType: string
```

A parent created this way has no attributes of its own, so to give it attributes, such as `required`, declare it with `object()` first and then add its nested properties:

```python
schema = (
    Schema(name="users")
    .object("address", required=True)
    .string("address.street")
)
```

Brackets after a parent name create an array instead of an object. With `[]`, the parent becomes an array of objects, and with `[N]`, an array of objects with at most N items:

```python
schema = (
    Schema(name="users")
    .string("friends[10].name")
)

schema.show()
```

```yaml
name: users
properties:
- name: friends
  logicalType: array
  logicalTypeOptions:
    maxItems: 10
  items:
    logicalType: object
    properties:
    - name: name
      logicalType: string
```

Brackets can also follow the last name in the path, and then the builder adds an array whose items have the builder's logical type. For example, `string("tags[]")` adds `tags` as an array of strings, and `int32("scores[3]")` adds `scores` as an array of at most 3 integers:

```python
schema = Schema(name="users").string("tags[]")

schema["tags"].logicalType
# → 'array'

schema["tags"].items.logicalType
# → 'string'
```

Brackets on a parent only matter when the parent does not exist yet. An existing parent is reused as it is, so it must already be able to hold nested properties, as an object or an array of objects can.

Raises `SchemaError` if an existing parent cannot hold nested properties, such as adding `name.first` when `name` is a `string`. Only the builders create missing parents, while [`add()`](#add) needs the parent to exist.

## Type Shortcuts

### Use Shortcut Builders

Some types need more than a logical type. A 32-bit integer, for example, is an `integer` plus the `i32` format option, and a timestamp without timezone is a `timestamp` plus `timezone: false`. Shortcut builders add the property with its logical type and that extra detail in one call:

| Shortcut | Adds |
|---|---|
| `int8(path)`, `int16(path)`, `int32(path)`, `int64(path)`, `int128(path)` | `integer` with the `format` option `i8`, `i16`, `i32`, `i64`, or `i128` |
| `uint8(path)`, `uint16(path)`, `uint32(path)`, `uint64(path)`, `uint128(path)` | `integer` with the unsigned `format` option `u8`, `u16`, `u32`, `u64`, or `u128` |
| `float32(path)`, `float64(path)` | `number` with the `format` option `f32` or `f64` |
| `decimal(path, precision, scale=None)` | `number` with `precision` and `scale` |
| `uuid(path)` | `string` with the `format` option `uuid` |
| `varchar(path, length=None)` | `string` with the `maxLength` option set to `length` |
| `char(path)` | `string` with the `minLength` and `maxLength` options, both set to 1 |
| `binary(path)` | `string` with `binary: true`, for raw bytes |
| `fixed(path, size)` | `binary` with `typeSize`, the size in bytes |
| `time_millis(path)`, `time_micros(path)`, `time_nanos(path)` | `time` with `timeUnit` set to `millis`, `micros`, or `nanos` |
| `timestamp_millis(path)`, `timestamp_micros(path)`, `timestamp_nanos(path)` | `timestamp` with `timeUnit` set to `millis`, `micros`, or `nanos` |
| `timestamp_ntz(path, timeUnit=None)` | `timestamp` with the `timezone` option set to `false` |

Each shortcut returns the schema and accepts the same `logicalTypeOptions` and keyword attributes as the [type builders](#type-builders), plus the options its type accepts.

Each shortcut writes options such as `format` in `logicalTypeOptions`, and attributes such as `precision` in `customProperties`, as [Writing Schemas](writing-schemas.md#add-custom-properties) describes:

```python
schema = (
    Schema(name="orders")
    .uuid("id", required=True, primaryKey=True)
    .int32("quantity")
    .decimal("total", precision=10, scale=2)
    .timestamp_ntz("created_at")
)
schema.show()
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

A property built with a plain builder can leave out its size or unit, and [Defaults When a Type Detail Is Missing](#defaults-when-a-type-detail-is-missing) lists what conversions assume in that case.

### Defaults When a Type Detail Is Missing

A property built with a plain builder, such as `integer()` or `timestamp()`, can leave out its size, unit, or timezone. When that happens, the Spark and Avro converters fill the gap with the same default:

| Property | Default |
|---|---|
| `integer` without a `format` | a 32-bit integer (`i32`) |
| `number` without a `format` | a 32-bit float (`f32`) |
| `time` or `timestamp` without a `timeUnit` | `micros` |
| `timestamp` | carries its timezone, unless its `timezone` option is `false` |

The `int32`, `float32`, `time_micros`, and `timestamp_micros` shortcuts write these same defaults into the schema explicitly:

```python
schema = (
    Schema(name="events")
    .integer("count")
    .int32("total")
)

schema.show()
```

```yaml
name: events
properties:
- name: count
  logicalType: integer
- name: total
  logicalType: integer
  logicalTypeOptions:
    format: i32
```

Both properties convert to the same 32-bit integer, and [Schema Conversions and Evolution](schema-conversions-and-evolution.md) shows how each format maps these types.

### Numeric Shortcuts

`int8()` to `int128()`, `uint8()` to `uint128()`, `float32()`, and `float64()` add an `integer` or a `number` with the matching `format` option. Each one takes only the path, plus the numeric options of its type:

```python
schema = (
    Schema(name="metrics")
    .uint16("port")
    .float64("ratio")
)

schema.show()
```

```yaml
name: metrics
properties:
- name: port
  logicalType: integer
  logicalTypeOptions:
    format: u16
- name: ratio
  logicalType: number
  logicalTypeOptions:
    format: f64
```

### decimal()

Adds a `number` with `precision` digits, `scale` of them after the point, and writes both in `customProperties`. If `scale` is left out, the decimal has no digits after the point.

```python
decimal(path, precision, scale=None, *, multipleOf=None, minimum=None, maximum=None, exclusiveMinimum=None, exclusiveMaximum=None, logicalTypeOptions=None, **attributes) -> Schema
```

```python
Schema(name="orders").decimal("total", precision=10, scale=2)
```

Raises `ModelError` if `precision` is less than 1 or `scale` is less than 0.

### String Shortcuts

`uuid()` adds a `string` with the `uuid` format, and `varchar()` adds a `string` with at most `length` characters. If a `varchar` leaves out `length`, it is a plain `string` with no length limit.

`char()` adds a `string` that always holds one character. For now, `char` still accepts a different `length` with a `DeprecationWarning`, and the next major version removes that argument. For longer text, use `string` or `varchar` instead.

```python
uuid(path, *, logicalTypeOptions=None, **attributes) -> Schema
varchar(path, length=None, *, minLength=None, pattern=None, format=None, logicalTypeOptions=None, **attributes) -> Schema
char(path, length=None, *, pattern=None, logicalTypeOptions=None, **attributes) -> Schema
```

```python
schema = (
    Schema(name="orders")
    .uuid("id")
    .varchar("status", 20)
    .char("grade")
)

schema.show()
```

```yaml
name: orders
properties:
- name: id
  logicalType: string
  logicalTypeOptions:
    format: uuid
- name: status
  logicalType: string
  logicalTypeOptions:
    maxLength: 20
- name: grade
  logicalType: string
  logicalTypeOptions:
    minLength: 1
    maxLength: 1
```

### binary() and fixed()

`binary()` adds a `string` that holds raw bytes and sets the `binary` custom property. `fixed()` adds a binary of exactly `size` bytes and writes the size as the `typeSize` custom property.

```python
binary(path, *, minLength=None, maxLength=None, logicalTypeOptions=None, **attributes) -> Schema
fixed(path, size, *, logicalTypeOptions=None, **attributes) -> Schema
```

```python
schema = (
    Schema(name="files")
    .fixed("hash", 16)
)

schema.show()
```

```yaml
name: files
properties:
- name: hash
  logicalType: string
  customProperties:
  - property: binary
    value: true
  - property: typeSize
    value: 16
```

`fixed()` raises `ModelError` if `size` is less than 1.

### Temporal Shortcuts

`time_millis()`, `time_micros()`, and `time_nanos()` add a `time` with the unit in their name, and `timestamp_millis()`, `timestamp_micros()`, and `timestamp_nanos()` do the same for a `timestamp`. `timestamp_ntz()` adds a `timestamp` with the `timezone` option set to `false` and, like `time()` and `timestamp()`, takes the unit as its second argument.

```python
time_millis(path, *, format=None, minimum=None, maximum=None, exclusiveMinimum=None, exclusiveMaximum=None, logicalTypeOptions=None, **attributes) -> Schema
timestamp_millis(path, *, format=None, minimum=None, maximum=None, exclusiveMinimum=None, exclusiveMaximum=None, defaultTimezone=None, logicalTypeOptions=None, **attributes) -> Schema
timestamp_ntz(path, timeUnit=None, *, format=None, minimum=None, maximum=None, exclusiveMinimum=None, exclusiveMaximum=None, logicalTypeOptions=None, **attributes) -> Schema
```

The `micros` and `nanos` variants share the signature of their `millis` variant.

```python
schema = (
    Schema(name="events")
    .timestamp_millis("created_at")
    .timestamp_ntz("updated_at", "nanos")
)

schema.show()
```

```yaml
name: events
properties:
- name: created_at
  logicalType: timestamp
  customProperties:
  - property: timeUnit
    value: millis
- name: updated_at
  logicalType: timestamp
  logicalTypeOptions:
    timezone: false
  customProperties:
  - property: timeUnit
    value: nanos
```

`timestamp_ntz()` raises `ModelError` if `timeUnit` is not `millis`, `micros`, or `nanos`.

## Property Operations

### rename_property()

Renames a property and keeps its type, documentation, and nested properties as they are. Names are case sensitive.

```python
rename_property(path, new_name) -> Schema
```

To rename a nested property, give its dotted path:

```python
schema.rename_property("email", "email_address").rename_property("address.city", "town")
```

Raises `PropertyNotFoundError` if the property does not exist, or `SchemaError` if the new name is empty or a sibling already has it:

```python
schema.rename_property("id", "email_address")
# → SchemaError: Duplicate property `email_address`
```

### to_type()

Gives an existing property a new logical type, without checking whether the old one is compatible. The property changes in place, and `to_type()` returns it.

```python
property.to_type(type, precision=None, scale=None, length=None, size=None, time_unit=None, of=None, key=None, value=None, dimensions=None) -> SchemaProperty
```

`type` accepts any ODCS logical type (`string`, `integer`, `number`, `boolean`, `date`, `timestamp`, `time`, `object`, `array`, `map`, `vector`) or any shortcut name (`int8` to `int128`, `uint8` to `uint128`, `float32`, `float64`, `decimal`, `uuid`, `varchar`, `char`, `binary`, `fixed`, `time_millis`, `time_micros`, `time_nanos`, `timestamp_millis`, `timestamp_micros`, `timestamp_nanos`, `timestamp_ntz`).

```python
schema = (
    Schema(name="orders")
    .string("id", description="Order id", required=True)
    .float32("total")
)

schema["id"].to_type("int64")
schema["total"].to_type("decimal", precision=10, scale=2)
schema.show()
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

The new logical type replaces everything that belonged to the old one, which is why `total` lost its `f32` format:

| Replaced | Kept |
|---|---|
| The physical type (`physicalType`) | Documentation, such as `description` |
| The type options (`logicalTypeOptions`) | Constraints, such as `required` |
| `binary`, `precision`, `scale`, `typeSize`, and `timeUnit` | The type name and namespace (`typeName` and `namespace`) |
| Nested properties (`properties`, `items`, and `map`) | Custom properties without a vendor |
| The default value (the `default` custom property) | |
| Custom properties with a vendor, such as Avro's `avro.java.string` | |

Each logical type also writes its defaults into the schema:

| Type | Writes |
|---|---|
| `integer` | the `i32` format |
| `number` | the `f32` format |
| `time`, `timestamp`, `timestamp_ntz` | the `micros` unit |
| `timestamp` | also `timezone: true` |
| `timestamp_ntz` | also `timezone: false` |
| `vector` | the `float32` element type. It still needs `dimensions` |
| `object` | an empty list of nested properties |

Some types take keyword arguments that set their details, and any argument left out takes its default:

| Type | Arguments | Default | Accepted values |
|---|---|---|---|
| `decimal` | `precision`, `scale` | 10 and 0 | precision of at least 1, scale of at least 0 |
| `number` | `precision`, `scale` | none | given either one, the `number` becomes a decimal, so `to_type("number", scale=2)` gives precision 10 and scale 2 |
| `varchar` | `length`, the maximum length | no length limit | at least 1 |
| `fixed` | `size`, in bytes | none, so a `fixed` always needs it | at least 1 |
| `time`, `timestamp`, `timestamp_ntz` | `time_unit` | `micros` | `millis`, `micros`, or `nanos` |
| `array` | `of`, the item type | `string` | any name `to_type()` accepts |
| `map` | `key` and `value` | `string` | any name `to_type()` accepts |
| `vector` | `of` and `dimensions` | `float32`, and no default for `dimensions` | the same values as the [`vector` builder](#vector) |

A `char` always has length 1 and takes no arguments.

```python
schema["created_at"].to_type("timestamp_ntz", time_unit="millis")
schema["embedding"].to_type("vector", of="float16", dimensions=768)
```

Raises `SchemaError` for an unknown type name or an argument with an invalid value, such as `to_type("decimal", precision=0)` or `to_type("fixed")`, and leaves the property unchanged in both cases. Raises `TypeError` for an argument that does not apply to the type, such as `length` in `to_type("int32", length=5)` or `time_unit` in `to_type("time_millis", time_unit="nanos")`.

### to_*() Methods

Each type name that [`to_type()`](#to_type) accepts has a method of its own, named after the type with a `to_` prefix. `to_type()` calls these methods, so each one replaces and keeps the same attributes, writes the same defaults, raises the same errors, and changes the property in place and returns it:

| Methods | Arguments |
|---|---|
| `to_string()`, `to_char()`, `to_uuid()`, `to_binary()` | none |
| `to_varchar(length=None)` | maximum length |
| `to_fixed(size=None)` | size in bytes, required |
| `to_integer()`, `to_int8()` to `to_int128()`, `to_uint8()` to `to_uint128()` | none. `to_integer()` gives `i32` |
| `to_number(precision=None, scale=None)` | `f32`, or a decimal when given either argument |
| `to_float32()`, `to_float64()` | none |
| `to_decimal(precision=None, scale=None)` | 10 and 0 by default |
| `to_boolean()`, `to_date()`, `to_object()` | none |
| `to_time(time_unit=None)`, `to_timestamp(time_unit=None)`, `to_timestamp_ntz(time_unit=None)` | `micros` by default |
| `to_time_millis()`, `to_time_micros()`, `to_time_nanos()` | none |
| `to_timestamp_millis()`, `to_timestamp_micros()`, `to_timestamp_nanos()` | none |
| `to_array(of=None)` | item type, `string` by default |
| `to_map(key=None, value=None)` | key and value types, `string` by default |
| `to_vector(of=None, dimensions=None)` | element type, `float32` by default, and dimensions, required |

```python
schema["id"].to_int64()
schema["total"].to_decimal(10, 2)
schema["tags"].to_array("int32")
```

## Schema Inspection

### Access by Path

`schema[path]` returns the property at a [dotted path](#dotted-paths), and `path in schema` tells whether a property exists there.

```python
schema[path] -> SchemaProperty
path in schema -> bool
```

```python
schema = Schema(name="customers").string("address.city")

schema["address.city"].logicalType
# → 'string'

"address.zip" in schema
# → False
```

`schema[path]` raises `PropertyNotFoundError` if the property does not exist.

### show()

Prints a schema, or a property and its nested properties, as colored YAML. The colors come from the `solarized-dark` theme by default, and `theme` accepts the name of any [Pygments style](https://pygments.org/styles/), such as `"dracula"` or `"nord"`.

```python
show(theme=None) -> None
```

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

```python
schema["home_address.zip_code"].show("dracula")
```

Raises `SchemaError` if the theme does not exist.

### normalize_field_names()

Renames every property to one case, nested ones included, and uses snake case by default.

```python
normalize_field_names(case=None) -> Schema
```

```python
schema = (
    Schema(name="users")
    .string("First Name")
    .object("Home Address")
)
schema.string("Home Address.Zip Code")

schema.normalize_field_names().show()
```

```yaml
name: users
properties:
- name: first_name
  logicalType: string
- name: home_address
  logicalType: object
  properties:
  - name: zip_code
    logicalType: string
```

This table shows how each case renames `First Name`:

| Case | Result |
|---|---|
| `snake` (default) | `first_name` |
| `camel` | `firstName` |
| `pascal` | `FirstName` |
| `macro` | `FIRST_NAME` |
| `kebab` | `first-name` |
| `cobol` | `FIRST-NAME` |
| `flat` | `firstname` |
| `upperflat` | `FIRSTNAME` |

Raises `SchemaError` if the case is unknown, or if two siblings end up with the same name.

### sort()

Orders the properties by name at every level, ignoring case.

```python
sort() -> Schema
```

Since case is ignored, `Age` comes before `name`:

```python
schema = (
    Schema(name="users")
    .string("name")
    .string("Age")
    .sort()
)

[property.name for property in schema.properties]
# → ['Age', 'name']
```

### clone()

Returns an independent copy of a schema or a property, so edits to the copy leave the original unchanged.

```python
clone() -> Schema
```

```python
schema = Schema(name="users").string("nick")
draft = schema.clone().string("nickname")

"nickname" in schema
# → False
```

## Field Discovery

Nine utility search methods return the properties that match a rule, in a dict that maps each full path, such as `customer.email`, to its property. The search covers nested properties and leaves the schema unchanged. To get only the paths, pass the result to `list()`. [`auto_classify()`](#auto_classify) builds on two of them to classify the properties by their names.

The examples in this section use this schema:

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
```

### find_primary_keys()

Returns the properties with `primaryKey` set, in the order of their `primaryKeyPosition`, followed by the ones without a position, in schema order.

```python
find_primary_keys() -> dict[str, SchemaProperty]
```

In the example schema, `tenant_id` comes first because its position is 1:

```python
list(schema.find_primary_keys())
# → ['tenant_id', 'order_id']
```

### find_partition_columns()

Returns the properties with `partitioned` set, in the order of their `partitionKeyPosition`, followed by the ones without a position, in schema order.

```python
find_partition_columns() -> dict[str, SchemaProperty]
```

```python
list(schema.find_partition_columns())
# → ['order_date']
```

### find_required_fields()

Returns the properties with `required` set, in schema order.

```python
find_required_fields() -> dict[str, SchemaProperty]
```

```python
list(schema.find_required_fields())
# → ['order_id', 'tenant_id', 'customer.email']
```

### find_fields_classified_as()

Returns the properties whose `classification` equals the given value exactly, such as `"pii"`, in schema order.

```python
find_fields_classified_as(classification) -> dict[str, SchemaProperty]
```

```python
list(schema.find_fields_classified_as("pii"))
# → ['customer.email', 'customer.phone']
```

### find_undocumented_fields()

Returns the properties without a description, in schema order, and counts a blank description as no description.

```python
find_undocumented_fields() -> dict[str, SchemaProperty]
```

In the example schema, only `customer` has a description, so the method returns every other property:

```python
list(schema.find_undocumented_fields())
# → ['order_id', 'tenant_id', 'order_date', 'customer.email', 'customer.phone']
```

### find_sensitive_candidates()

Returns the properties whose name suggests sensitive data, such as a password, a card number, a bank account, or a health condition, in schema order.

```python
find_sensitive_candidates(terms: str | list[str] = None) -> dict[str, SchemaProperty]
```

This method, [`find_pii_candidates()`](#find_pii_candidates), and [`auto_classify()`](#auto_classify) share their own example schema:

```python
customers = (
    Schema(name="customers")
    .string("cpf")
    .string("Password")
    .string("customerEmail")
    .string("bank_account")
    .string("bio")
)
```

```python
list(customers.find_sensitive_candidates())
# → ['Password', 'bank_account']
```

### find_pii_candidates()

Returns the properties whose name suggests personal data, such as a name, an email, an address, or an identity document, in schema order. The properties that [`find_sensitive_candidates()`](#find_sensitive_candidates) returns are left out, so a field is never a candidate for both.

```python
find_pii_candidates(terms: str | list[str] = None) -> dict[str, SchemaProperty]
```

```python
list(customers.find_pii_candidates())
# → ['cpf', 'customerEmail']
```

### Which Fields Are Candidates

Both methods look only at fields that hold a value. An object such as `address` is never a candidate, but its nested `address.street` can be. A field that already has a `classification` is never returned either.

Names are compared by whole words, in any case and with any separator. `customerEmail`, `E-Mail 2`, `DT_NASCIMENTO`, `nome da mãe`, and `phones` are all PII candidates, while `file_name`, `statement_id`, `hotel`, `compass`, and `token_count` are not candidates.

The built-in terms cover English, Portuguese, Spanish, French, and German, plus identity documents of several countries, such as CPF, CNPJ, SSN, DNI, CURP, and Aadhaar.

To find names specific to a company, pass one term or a list of terms in `terms`. They are searched along with the built-in ones:

```python
employees = Schema(name="employees").string("nr_matricula").string("bio")

list(employees.find_pii_candidates(terms="matricula"))
# → ['nr_matricula']
```

### auto_classify()

Classifies as `sensitive` the properties that [`find_sensitive_candidates()`](#find_sensitive_candidates) returns, and as `pii` the ones that [`find_pii_candidates()`](#find_pii_candidates) returns. A property that already has a classification keeps it.

```python
auto_classify() -> Schema
```

```python
customers.auto_classify()

customers["cpf"].classification
# → 'pii'

customers["Password"].classification
# → 'sensitive'

customers["bio"].classification
# → None
```

Each step of `auto_classify()` can also run on its own, for example to review the candidates with [`show()`](#show) before classifying them, or to pass `terms`:

```python
customers.find_sensitive_candidates().classify("sensitive")
customers.find_pii_candidates().classify("pii")
```

### find_all_fields()

Returns every property, nested ones included, with parents before their children.

```python
find_all_fields() -> dict[str, SchemaProperty]
```

For the example schema, it returns all six properties:

```python
list(schema.find_all_fields())
# → ['order_id', 'tenant_id', 'order_date', 'customer', 'customer.email', 'customer.phone']
```

### find()

Returns the properties whose full path matches a glob pattern, in schema order. Without a pattern, it returns every property, the same as [`find_all_fields()`](#find_all_fields).

```python
find(pattern: str = None, case_sensitive: bool = None) -> dict[str, SchemaProperty]
```

The pattern is a dotted path, such as `customer.email`, and can use these wildcards:

- **`*`:** any part of a single name. It never crosses a `.`, so it stays within one level.
- **`?`:** exactly one character.
- **`[abc]`:** one of the characters between the brackets.
- **`**`:** in place of a whole name, zero or more names, so the pattern reaches any depth.

On the example schema, a lone `*` lists the top-level properties:

```python
list(schema.find("*"))
# → ['order_id', 'tenant_id', 'order_date', 'customer']
```

A wildcard can also fill in part of a name, or reach a nested property at any depth:

```python
list(schema.find("*_id"))
# → ['order_id', 'tenant_id']

list(schema.find("**.email"))
# → ['customer.email']
```

Matching is case-sensitive. With `case_sensitive=False`, case is ignored:

```python
list(schema.find("CUSTOMER.*", case_sensitive=False))
# → ['customer.email', 'customer.phone']
```

## Summarize a Schema

### summary()

Gathers the results of the first four search methods into a single dict, with each property named by its full path. The dict has these keys:

- **`fields`:** the number of properties, nested ones and object parents included.
- **`primary_keys`, `partitions`, and `required`:** the paths of the primary key, partition, and required properties.
- **One key per classification:** each classification found in the schema, such as `"pii"`, gets its own key, which lists the paths that have it.

```python
summary() -> dict[str, Any]
```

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

### show_summary()

Prints the dict that [`summary()`](#summary) returns as colored YAML. Like `show()`, it uses the `solarized-dark` theme by default and accepts any [Pygments style](https://pygments.org/styles/), such as `schema.show_summary("dracula")`.

```python
show_summary(theme=None) -> None
```

For the schema in the [`summary()`](#summary) example, it prints:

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

Raises `SchemaError` if the theme does not exist.

## Validation and Errors

Import the schema exceptions from `tiozin.exceptions`:

```python
from tiozin.exceptions import ModelError, PropertyNotFoundError, SchemaError
```

Since `PropertyNotFoundError` is a kind of `SchemaError`, catching `SchemaError` also catches it:

| Exception | Raised when | Example |
|---|---|---|
| `PropertyNotFoundError` | A path names a property that does not exist, in `schema[path]`, `remove()`, `rename_property()`, or a missing parent in `add()`. | `schema.remove("country")` |
| `SchemaError` | Two siblings would share a name. Names are case sensitive, so `id` and `ID` can coexist. | `Schema(name="users").string("id").string("id")` |
| `SchemaError` | A new name is empty. | `schema.rename_property("id", "")` |
| `SchemaError` | A path is invalid. | `schema.string("a..b")`, `schema.string("a[x].b")` |
| `SchemaError` | A parent cannot hold nested properties. | `schema.string("name").string("name.first")` |
| `SchemaError` | A vector has no `dimensions`, `dimensions` less than 1, or an unknown `of`. | `schema.vector("embedding")` |
| `SchemaError` | `to_type()` gets an unknown type name or an argument with an invalid value. The property stays unchanged. | `to_type("decimal", precision=0)`, `to_type("fixed")` |
| `SchemaError` | `show()` or `show_summary()` gets an unknown theme, or `normalize_field_names()` an unknown case. | `schema.show("nope")` |
| `ModelError` | A builder, `add()`, or `Schema()` gets an attribute that ODCS does not define. | `schema.string("a", colour="blue")` |
| `ModelError` | An attribute has an invalid value, such as a `precision` below 1, a `scale` below 0, a `fixed` size below 1, or a `timeUnit` other than `millis`, `micros`, or `nanos`. | `schema.decimal("total", precision=0)` |
| `ModelError` | `add()`, `array()`, or `map()` gets a type that is not an ODCS logical type. | `schema.array("scores", of="int32")` |
| `ModelError` | The `logicalTypeOptions` dict holds an option of another type. | `schema.string("a", logicalTypeOptions={"minimum": 1})` |
| `TypeError` | `to_type()` gets an argument that does not apply to the type. | `to_type("int32", length=5)` |

`char()` with a `length` other than 1 emits a `DeprecationWarning` instead of raising.

## Next Steps

- [Schema Reference](index.md): how Tiozin reads the schema files these methods produce.
- [Schema Conversions and Evolution](schema-conversions-and-evolution.md): convert a schema to Spark or Avro, evolve it, and copy its documentation.
- [How to Use Schemas in Jobs](../how-to/how-to-use-schemas.md): attach a schema to a step and read it from a plugin.

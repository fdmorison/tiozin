# Writing Schemas

A schema describes the fields of a dataset: their names, their types, and what they hold. Tiozin schemas follow the [Open Data Contract Standard (ODCS) v3.2.0](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/), and a schema can be written in YAML or built in Python.

## Schema Structure

The following schema describes a `customers` dataset with three properties, one of them nested inside another:

```yaml
name: customers
description: Customer records
properties:
  - name: id
    logicalType: integer
    required: true
    primaryKey: true
  - name: email
    logicalType: string
    required: true
    classification: pii
  - name: address
    logicalType: object
    properties:
      - name: city
        logicalType: string
```

The file holds a single ODCS [schema object](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) rather than a complete data contract, because the schema registry stores schema objects. The ODCS specification describes every key a schema object accepts.

When a schema leaves out `physicalType`, Tiozin sets it to `table`.

To load a schema file in code, pass its path to [`Schema.from_file()`](schema-api-reference.md):

```python
from tiozin import Schema

schema = Schema.from_file("examples/schemas/tiozin.eu.ecommerce.sales.raw.storefront.customers.yaml")
schema.name
# → 'customers'
```

## Properties and Attributes

Each item under `properties` describes one field with ODCS attributes, listed in full in the [ODCS schema specification](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/). Tiozin gives three of them a specific use, and the following property sets all three:

```yaml
properties:
  - name: email
    logicalType: string
    physicalType: varchar
    classification: pii
```

Each of the three works as follows:

- **`logicalType`:** The canonical type of the property. Converters choose the type in another format from the `logicalType`, its options, and the [Tiozin conventions](#add-custom-properties).
- **`physicalType`:** The type as the source wrote it, such as `varchar` or `bigint`. It is there only for debugging and manual reading, and converters never use it to choose a type.
- **`classification`:** Free text that [`find_fields_classified_as()`](schema-api-reference.md#field-discovery) matches exactly, so `pii` and `PII` count as two different classifications. [`auto_classify()`](schema-api-reference.md#auto_classify) fills it in from the field names, with `sensitive` or `pii`.

## Nested Properties

A property can hold other properties inside an `object`, an `array`, or a `map`, and the [ODCS schema specification](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) describes how each one nests. The following example has one of each:

```yaml
properties:
  - name: address
    logicalType: object
    properties:
      - name: city
        logicalType: string
  - name: orders
    logicalType: array
    items:
      logicalType: object
      properties:
        - name: order_id
          logicalType: integer
  - name: preferences
    logicalType: map
    map:
      key:
        logicalType: string
      value:
        logicalType: string
```

When an array leaves out its `items`, Tiozin gives them a `string` definition, so `logicalType: array` alone describes an array of strings. Maps work the same way: a missing `key` or `value` becomes `string`, so `logicalType: map` alone describes a map from strings to strings.

A nested property is identified by its full path, with names joined by dots, such as `address.city`. A path crosses an array into the properties of its items and a map into the properties of its values, so `orders.order_id` refers to the `order_id` of each item in `orders`. The same path reads the property back from a loaded schema:

```python
schema["orders.order_id"].logicalType
# → 'integer'
```

Properties at the same level must have unique names, or the schema fails to load with `Duplicate property`. Names are case sensitive, so `id` and `ID` can sit side by side.

Paths also build nested properties. Given a path, the Python builders introduced in the next section create any missing parent, and a plain dotted path creates it as an object:

```python
schema = (
    Schema(name="customers")
    .string("address.city")
)

schema.show()
```

```yaml
name: customers
properties:
- name: address
  logicalType: object
  properties:
  - name: city
    logicalType: string
```

When brackets follow a parent name, the builder creates an array of objects instead. With `[]` the array has no size limit, and with `[N]` it holds at most N items:

```python
schema = (
    Schema(name="customers")
    .string("friends[10].name")
)

schema.show()
```

```yaml
name: customers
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

When brackets follow the last name in the path, the builder adds an array of its own type, so `string("tags[]")` adds an array of strings. The [Schema API Reference](schema-api-reference.md#create-missing-parents) covers the remaining rules for missing parents.

## Define Schemas in Python

The [`Schema`](schema-api-reference.md) class builds the same schema in code. Each builder method adds one property and returns the schema, so the calls can be chained. The following code builds the customers schema from [Schema Structure](#schema-structure):

```python
from tiozin import Schema

schema = (
    Schema(name="customers", description="Customer records")
    .integer("id", required=True, primaryKey=True)
    .string("email", required=True, classification="pii")
    .object("address")
    .string("address.city")
)
```

`show()` prints the schema as colored YAML, and the result matches the file:

```python
schema.show()
```

```yaml
name: customers
description: Customer records
properties:
- name: id
  logicalType: integer
  required: true
  primaryKey: true
- name: email
  logicalType: string
  required: true
  classification: pii
- name: address
  logicalType: object
  properties:
  - name: city
    logicalType: string
```

Keyword arguments such as `required` or `classification` set ODCS attributes on the new property, under the same names the YAML uses.

Each builder is named after a logical type: `string`, `integer`, `number`, `boolean`, `date`, `timestamp`, `time`, `object`, `array`, `map`, and `vector`. Most of them take only a path, but three take a little more: `array()` takes the type of its items in `of`, `map()` takes the type of its values in `value` and uses string keys by default, and `vector()` needs its `dimensions`. The following schema uses all three:

```python
schema = (
    Schema(name="customers")
    .array("tags", of="string")
    .map("preferences", value="string")
    .vector("embedding", dimensions=768)
)

schema.show()
```

```yaml
name: customers
properties:
- name: tags
  logicalType: array
  items:
    logicalType: string
- name: preferences
  logicalType: map
  map:
    key:
      logicalType: string
    value:
      logicalType: string
- name: embedding
  logicalType: vector
  logicalTypeOptions:
    dimensions: 768
    elementType: float32
```

## Type Shortcuts and Constraints

Some types need more than a logical type. A 64-bit integer, for example, is an `integer` with the `i64` format option. Shortcut builders set the logical type and that detail in one call, and these are the ones used most:

- **`int32` and `int64`:** An `integer` with the `format` option `i32` or `i64`.
- **`float32`:** A `number` with the `format` option `f32`.
- **`decimal(path, precision, scale)`:** A `number` with a precision and a scale.
- **`uuid`:** A `string` with the `format` option `uuid`.
- **`varchar(path, length)`:** A `string` with the `maxLength` option set to `length`.
- **`timestamp_ntz`:** A `timestamp` without timezone, through the `timezone` option set to `false`.

The following schema uses each of them:

```python
schema = (
    Schema(name="orders")
    .uuid("id", required=True, primaryKey=True)
    .int32("quantity")
    .int64("customer_id")
    .float32("discount")
    .decimal("total", precision=10, scale=2)
    .varchar("status", 20)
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
- name: customer_id
  logicalType: integer
  logicalTypeOptions:
    format: i64
- name: discount
  logicalType: number
  logicalTypeOptions:
    format: f32
- name: total
  logicalType: number
  customProperties:
  - property: precision
    value: 10
  - property: scale
    value: 2
- name: status
  logicalType: string
  logicalTypeOptions:
    maxLength: 20
- name: created_at
  logicalType: timestamp
  logicalTypeOptions:
    timezone: false
```

Because ODCS has no option for the precision and scale of a decimal, Tiozin keeps them as [custom properties](#add-custom-properties) named `precision` and `scale`, as the `total` property shows.

Builders and shortcuts also accept the options of their logical type as keyword arguments, under the names ODCS uses, such as `minimum` and `maximum` for numbers, or `maxLength` and `pattern` for strings. Builders place each option under `logicalTypeOptions`, where a YAML file declares it too:

```python
schema = (
    Schema(name="orders")
    .int32("quantity", minimum=1, maximum=100)
    .string("coupon", maxLength=12, pattern="^[A-Z0-9]+$")
)

schema.show()
```

```yaml
name: orders
properties:
- name: quantity
  logicalType: integer
  logicalTypeOptions:
    format: i32
    minimum: 1
    maximum: 100
- name: coupon
  logicalType: string
  logicalTypeOptions:
    maxLength: 12
    pattern: ^[A-Z0-9]+$
```

The [ODCS schema specification](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) lists the options of each logical type, and the [Schema API Reference](schema-api-reference.md#use-shortcut-builders) lists every shortcut along with the options each builder accepts.

## Add Custom Properties

Tiozin checks every key as it loads a schema, so a key that ODCS does not define, such as a misspelled `requred`, makes the load fail with `ModelError`.

Metadata that ODCS has no key for goes under `customProperties` instead. Each entry has a `property` name and a `value`, and can also have a `description` and a `vendor`, the tool that owns it. The following entry records a retention period on the `email` property:

```yaml
properties:
  - name: email
    logicalType: string
    customProperties:
      - property: retentionDays
        value: 90
        description: Days before the address is deleted
```

### Tiozin Conventions

Some type details, such as the precision of a decimal, have no place in ODCS. Tiozin keeps them as custom properties with fixed names, called Tiozin conventions. Tiozin reads each convention as an attribute of the schema or property, writes it without vendor, and leaves it out when it is not set. The following conventions are available:

| Name | Lives on | Type | Meaning |
|---|---|---|---|
| `typeName` | `Schema`, `Property` | `str` | Name of the type, such as an Avro record, enum, or fixed type. |
| `namespace` | `Schema`, `Property` | `str` | Namespace of the type, such as `com.acme`. |
| `binary` | `Property` | `bool` | A string holds raw bytes. |
| `precision` | `Property` | `int`, at least 1 | Number of digits of a decimal number. |
| `scale` | `Property` | `int`, at least 0 | Number of digits after the point of a decimal number. |
| `typeSize` | `Property` | `int`, at least 1 | Size in bytes of a fixed-size binary type. |
| `timeUnit` | `Property` | `millis`, `micros`, or `nanos` | Unit of a timestamp or a time. |

The decimal from [Type Shortcuts and Constraints](#type-shortcuts-and-constraints) stores two of them, and each one reads back as an attribute of the property:

```yaml
properties:
  - name: total
    logicalType: number
    customProperties:
      - property: precision
        value: 10
      - property: scale
        value: 2
```

```python
schema["total"].precision
# → 10
```

Every converter reads and writes the conventions with the same meaning. When a converter reads a format attribute that has no convention, the attribute keeps its source name, and on a type it also carries the format as its vendor, such as `avro.java.string` with the vendor `avro`.

## Next Steps

- [How to Use Schemas in Jobs](../how-to/how-to-use-schemas.md): register a schema and attach it to a step.
- [Schema Conversions and Evolution](schema-conversions-and-evolution.md): convert a schema to other formats and evolve it with the data.
- [ODCS v3.2.0 schema object](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/): the full standard.
- [Schema API Reference](schema-api-reference.md): full method signatures and the rules behind each builder.

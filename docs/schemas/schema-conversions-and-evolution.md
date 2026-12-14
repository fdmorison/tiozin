# Schema Conversions and Evolution

A `Schema` follows the [Open Data Contract Standard (ODCS) v3.2.0](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) schema object, and it converts to and from the formats that engines use, such as Spark and Avro. A schema also merges with another schema, either to evolve a contract schema with the observed data or to copy the contract's documentation into the observed schema. The examples on this page build schemas with the builder methods from the [Schema API Reference](schema-api-reference.md).

## Convert Between Schema Formats

Tiozin has converters for [Apache Spark](https://spark.apache.org/docs/latest/) struct types and [Apache Avro](https://avro.apache.org/docs/) record schemas. Each format has a pair of methods: one converts a `Schema` to the format, and the other converts the format into a `Schema`. In the following example, `schema` is a `Schema` and `data` is a Spark DataFrame:

```python
from pyspark.sql.types import StructType
from tiozin import Schema

spark_schema = StructType.fromJson(schema.to_spark())
avro_schema = schema.to_avro()

observed = Schema.from_spark(data.schema.jsonValue())
```

Converters work with the JSON form of a schema, never with objects from the engine's library. `to_spark()` and `to_avro()` return that JSON form as a dict, so a `StructType` comes from passing the dict to `StructType.fromJson()`. `from_spark()` and `from_avro()` accept the JSON document as a dict or as a string, but not as a file path, and `data.schema.jsonValue()` supplies the dict for a DataFrame.

When a format cannot express an attribute of a schema, the converter stores the attribute elsewhere in the converted document, and converting the document back restores it. For Spark, the converter writes each part of the schema as follows:

- **The description of a property:** becomes the field comment.
- **Anything else on a property that the Spark type cannot express:** goes to the field metadata.
- **Schema-level attributes, such as the name:** go under a `metadata` key on the struct. Since `StructType.fromJson()` drops that key, these attributes survive only in the JSON form.

For Avro, the converter follows a similar mapping:

- **A property that is not required:** becomes a union with null that defaults to null, so a new optional field stays backward compatible in [Confluent Schema Registry](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html).
- **A description:** becomes `doc`.
- **Anything else Avro cannot express:** goes under an `odcs` key, on the record and on each field.

The four methods above are shortcuts for `to_format()` and `from_format()`, which take the format name as their first argument:

```python
schema.to_format("avro")
# same as schema.to_avro()

Schema.from_format("spark", data.schema.jsonValue())
# same as Schema.from_spark(data.schema.jsonValue())
```

If no converter exists for the format name, the call raises `SchemaError`. A family, a package of Tiozin plugins, can add its own format by registering a converter with `SchemaConverter.register()`. For example, [tio_duckdb](https://github.com/fdmorison/tio_duckdb) registers its `duckdb` format this way when the package is imported.

## Handle Time Types in Spark

Spark has no single type that reads a time from every source, so the `time_type` argument of `to_spark()` sets the Spark type of every `time` property and changes nothing else in the conversion. Each value works with different sources:

| `time_type` | Spark type | Compatible source | Limitations |
|---|---|---|---|
| `"timestamp_ntz"` (default) | `timestamp_ntz` | [JDBC](https://spark.apache.org/docs/latest/sql-data-sources-jdbc.html) sources on Spark 3.5 and 4.1 | Fails on a Parquet `TIME` column. Over JDBC, the date part of the value depends on the driver. Spark truncates `nanos` to microseconds. |
| `"time"` | `time(3)` for `millis`, `time(6)` for `micros` and `nanos` | [Parquet](https://parquet.apache.org/docs/) `TIME` columns on Spark 4.1, with `spark.sql.timeType.enabled=true` | Needs Spark 4.1 or later. Fails over JDBC. Spark truncates `nanos` to microseconds. |
| `"long"` | `long` | Parquet `TIME` columns on Spark 3.5 and 4.1 | Reads the raw number of units since midnight. Fails over JDBC. |
| `"string"` | `string` | JDBC sources on Spark 3.5 and 4.1 | Reads text such as `12:34:56`. Fails on a Parquet `TIME` column. |

Any other `time_type` value raises `SchemaError`.

With `"time"`, the precision follows the [`timeUnit`](schema-api-reference.md#use-shortcut-builders) of the property, and a time without `timeUnit` uses `micros`, so it becomes `time(6)`:

```python
schema = Schema(name="events").time("starts_at")

schema.to_spark(time_type="time")
# → {
#     "type": "struct",
#     "fields": [{"name": "starts_at", "type": "time(6)", "nullable": True, "metadata": {}}],
#     "metadata": {"name": "events"},
# }
```

Spark times go up to microseconds, so when a `nanos` time is written as `"time"` or `"timestamp_ntz"`, Tiozin logs a warning that Spark truncates its values when it reads the data.

With `"timestamp_ntz"`, `"long"`, or `"string"`, the Spark type alone no longer identifies the field as a time, so the converter writes the `time` logical type to the field metadata, and `Schema.from_spark()` converts the field back to a time:

```python
schema.to_spark()
# → {
#     "type": "struct",
#     "fields": [
#         {"name": "starts_at", "type": "timestamp_ntz", "nullable": True, "metadata": {"logicalType": "time"}},
#     ],
#     "metadata": {"name": "events"},
# }
```

## Evolve a Schema

`evolve()` merges an observed schema, such as one read from the data, into a contract schema, such as a schema file from the registry. The merge changes the contract in place:

```python
contract = (
    Schema(name="users")
    .integer("id", required=True, primaryKey=True)
)

observed = (
    Schema(name="users")
    .integer("id")
    .string("email")
)

contract.evolve(observed)
```

After the merge, `contract.show()` prints:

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

Three rules drive the merge:

- **Properties present in both schemas keep the contract's definition.** `id` stays required and stays the primary key, even though the observed `id` is neither. Integer formats, number formats, and decimal precision also stay as the contract defines them.
- **Properties only in the observed schema are added without constraints.** The new property and every property nested under it are not required, not part of the primary key, not unique, and not a partition column, which is why `email` shows `required: false`.
- **Properties only in the contract are kept.**

When the data carries larger numbers than the contract allows, `allow_numeric_promotion=True` lets numeric properties take the larger observed type:

```python
contract.evolve(observed, allow_numeric_promotion=True)
```

With this option, three more rules apply:

- **An integer in both schemas takes the observed format when it is larger and has the same sign.** A contract `integer("id")`, which is `i32`, becomes `i64` when the observed `id` comes from `int64("id")`. The format never narrows, so a contract `int64("id")` stays `i64` when the observed `id` is `i32`.
- **A floating point number in both schemas takes the observed format when it is larger.** A contract `number("price")`, which counts as `f32`, becomes `f64` when the observed `price` comes from `float64("price")`. The format never narrows, so a contract `float64("price")` stays `f64` when the observed `price` is `f32`.
- **A decimal in both schemas takes the observed precision when it is larger and the scale is the same.** A contract `decimal("price", 10, 2)` becomes `decimal(12,2)` when the observed `price` comes from `decimal("price", 12, 2)`. The precision never narrows, and it stays as it is when the scales differ, such as `decimal(10,2)` with `decimal(12,4)`. A contract `number` without precision stays as it is, so a float never turns into a decimal.

When the contract should follow the property order of the data instead of its own, `keep_observed_order=True` puts the properties in the observed order at every level, and properties only in the contract come last:

```python
contract = Schema(name="users").integer("id").string("email").string("name")
observed = Schema(name="users").string("name").integer("id").string("phone")

contract.evolve(observed, keep_observed_order=True)
list(contract.find_all_fields())
# → ['name', 'id', 'phone', 'email']
```

The rules apply at every level of nesting. Names are case sensitive, so `email` and `Email` are two different properties.

To evolve a step's contract with its data on every run, see [Evolve the Contract with the Data](../how-to/how-to-use-schemas.md#evolve-the-contract-with-the-data).

## Copy Documentation

`document_from()` works in the opposite direction: it copies the contract's documentation into the observed schema and leaves the observed structure and types unchanged:

```python
contract = Schema(name="users", description="App users").integer("id", description="User id")
observed = (
    Schema(name="users")
    .integer("id")
    .string("email")
)

observed.document_from(contract)
observed["id"].description
# → 'User id'
```

When the contract sets a documentation attribute, its value replaces the observed one. This applies to the schema itself and to every property whose name exists in both schemas, at every level of nesting. In the example, the observed schema also gets the description `App users`, while `email` stays undocumented because the contract has no such property.

Tiozin copies the following attributes:

- `description`
- `businessName`
- `tags`
- `synonyms`
- `authoritativeDefinitions`
- `classification`
- `examples`
- `criticalDataElement`

## Next Steps

- [How to Use Schemas in Jobs](../how-to/how-to-use-schemas.md): attach a contract schema to a step.
- [Schema Reference](index.md): how Tiozin reads a contract schema file.
- [Schema API Reference](schema-api-reference.md): build, edit, and search a schema in code.

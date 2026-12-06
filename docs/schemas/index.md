# Schema Reference

Tiozin describes data with one canonical schema model, the [`Schema`](schema-api-reference.md) object, which follows the schema object of the [Open Data Contract Standard (ODCS) v3.2.0](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/). A [schema registry](../concepts/registries.md) stores schemas and hands them to the steps of a job. Converters turn a `Schema` into other formats and back. Spark and Avro converters come built in, and a [family](../concepts/family.md) can register a converter for its own format.

## What the Schema Library Offers

### 1. A Fluent Builder API

Every builder method adds a property and returns the schema, so a whole schema fits in one chain of calls:

```python
from tiozin import Schema

schema = (
    Schema(name="customers", description="Customer records")
    .integer("id", required=True, primaryKey=True)
    .string("full_name", classification="pii")
    .string("email", required=True, classification="pii")
    .decimal("credit_limit", precision=10, scale=2)
    .string("address.city")
    .date("signup_date", partitioned=True)
)
```

### 2. Beautiful Rich Output

`show()` prints a schema, or any single property, as colored YAML in the terminal:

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
- name: full_name
  logicalType: string
  classification: pii
- name: email
  logicalType: string
  required: true
  classification: pii
- name: credit_limit
  logicalType: number
  customProperties:
  - property: precision
    value: 10
  - property: scale
    value: 2
- name: address
  logicalType: object
  properties:
  - name: city
    logicalType: string
- name: signup_date
  logicalType: date
  partitioned: true
```

To print a single property, index the schema by its name:

```python
schema["address"].show()
```

```yaml
name: address
logicalType: object
properties:
- name: city
  logicalType: string
```

`show()` also prints the fields returned by a `find_*()` method:

```python
schema.find_fields_classified_as("pii").show()
```

```yaml
full_name:
  name: full_name
  logicalType: string
  classification: pii
email:
  name: email
  logicalType: string
  required: true
  classification: pii
```

`show_summary()` prints a summary of the schema:

```python
schema.show_summary()
```

```yaml
fields: 7
primary_keys:
- id
partitions:
- signup_date
required:
- id
- email
pii:
- full_name
- email
```

See [`show()`](schema-api-reference.md#show) and [Summarize a Schema](schema-api-reference.md#summarize-a-schema) for details.

### 3. Converters Between Formats

The `to_*()` methods turn a schema into another format, and the `from_*()` methods read it back. In the example below, `data` is a Spark DataFrame:

```python
spark_schema = schema.to_spark()
avro_schema = schema.to_avro()

observed = Schema.from_spark(data.schema.jsonValue())
```

See [Convert Between Schema Formats](schema-conversions-and-evolution.md#convert-between-schema-formats) for details.

### 4. Schema Evolution

`evolve()` merges the schema found in the data into the contract. New fields are added as optional, and existing fields stay unchanged:

```python
contract = (
    Schema(name="customers")
    .integer("id", required=True, primaryKey=True)
    .string("email", required=True)
)

observed = (
    Schema(name="customers")
    .integer("id")
    .string("email")
    .string("phone")
)

contract.evolve(observed)
contract.show()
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
  required: true
- name: phone
  logicalType: string
  required: false
```

See [Evolve a Schema](schema-conversions-and-evolution.md#evolve-a-schema) for details.

### 5. Import Metadata From Another Schema

`document_from()` copies descriptions, classifications, tags, and other documentation from another schema, without changing fields or types:

```python
contract = (
    Schema(name="customers", description="Customer records")
    .integer("id", description="Unique customer identifier")
    .string("email", description="Customer email address", classification="pii", tags=["contact"])
)

observed = (
    Schema(name="customers")
    .integer("id")
    .string("email")
)

observed.document_from(contract)
observed.show()
```

```yaml
name: customers
description: Customer records
properties:
- name: id
  logicalType: integer
  description: Unique customer identifier
- name: email
  logicalType: string
  description: Customer email address
  tags:
  - contact
  classification: pii
```

[Copy Documentation](schema-conversions-and-evolution.md#copy-documentation) lists every attribute it copies.

### 6. Field Discovery

The `find_*()` methods look through the whole schema, nested fields included, and return every field that matches a criterion, such as being classified as `pii`.

Calling `describe()`, `classify()`, `set_tags()`, `add_tags()`, `require()`, `optional()`, or `to_string()` on the result changes all of those fields at once, and `show()` prints them:

```python
schema.find_fields_classified_as("pii").add_tags("gdpr").show()
```

```yaml
full_name:
  name: full_name
  logicalType: string
  tags:
  - gdpr
  classification: pii
email:
  name: email
  logicalType: string
  tags:
  - gdpr
  required: true
  classification: pii
```

`find()` selects fields by a glob pattern over their full path. Its result accepts the same calls as the `find_*()` methods:

```python
schema.find("address.*").require().show()
```

```yaml
address.city:
  name: city
  logicalType: string
  required: true
```

See [Field Discovery](schema-api-reference.md#field-discovery) for details.

### 7. Automatic Classification

`auto_classify()` reads the field names and classifies as `sensitive` the ones that suggest data such as a password or a bank account, and as `pii` the ones that suggest personal data such as an email or an identity document. It recognizes names in English, Portuguese, Spanish, French, and German:

```python
schema = (
    Schema(name="customers")
    .string("cpf")
    .string("Password")
    .string("customerEmail")
    .string("bank_account")
    .string("bio")
)

schema.auto_classify().show()
```

```yaml
name: customers
properties:
- name: cpf
  logicalType: string
  classification: pii
- name: Password
  logicalType: string
  classification: sensitive
- name: customerEmail
  logicalType: string
  classification: pii
- name: bank_account
  logicalType: string
  classification: sensitive
- name: bio
  logicalType: string
```

See [`auto_classify()`](schema-api-reference.md#auto_classify) for details.

## Where to Go Next

- [Writing Schemas](writing-schemas.md): write a schema in YAML or build it in Python, step by step.
- [Schema API Reference](schema-api-reference.md): every builder, query and schema operation, with signatures and examples.
- [Schema Conversions and Evolution](schema-conversions-and-evolution.md): convert to and from Spark and Avro, evolve a schema with the data, and copy documentation.

To attach a schema to a job step, see [How to Use Schemas in Jobs](../how-to/how-to-use-schemas.md).

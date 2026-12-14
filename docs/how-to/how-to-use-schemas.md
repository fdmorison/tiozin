# How to Use Schemas in Jobs

Tiozin uses the [Open Data Contract Standard (ODCS) v3.2.0](https://bitol-io.github.io/open-data-contract-standard/v3.2.0/schema/) as its canonical schema format. Schemas are stored in a registry, which makes them available to plugin code and lineage events.

## Configure the Registry

Tiozin includes [`FileSchemaRegistry`](../tio_kernel/file-schema-registry.md), the simplest schema registry, which loads YAML schema files from a configured directory. This guide uses it in every example, and other plugins can provide registries backed by different services.

Configure it in the `tiozin.yaml` file:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
```

Each YAML file defines a schema, and its filename determines the subject used to retrieve it from the registry. For example, `customers.yaml` defines the `customers` subject.

## Define a Schema

A schema file lists the properties of a dataset, as in the `customers.yaml` file:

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
```

See [Schema Reference](../schemas/index.md) for the supported properties and types.

## Attach a Schema to a Job Step

To attach a schema, set `schema_subject` to its subject on an Input, Transform, or Output:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    path: examples/data/ecommerce/customers.csv
    format: csv
    schema_subject: tiozin.eu.ecommerce.sales.raw.storefront.customers
```

When the step runs, Tiozin resolves the schema from the registry, makes it available as `self.context.output_schema` in plugin code, and includes it in the step's lineage event.

## Use Automatic Subject Resolution

Instead of writing the subject by hand, set `schema_subject: auto` to derive it from the active job context.

By default, Tiozin renders the subject from this template:

```text
{{org}}.{{region}}.{{domain}}.{{subdomain}}.{{layer}}.{{product}}.{{model}}
```

To use another template, set `subject_template` on the schema registry in the `tiozin.yaml` file:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    subject_template: "{{domain}}.{{layer}}.{{product}}.{{model}}"
```

The template accepts any [Jinja](https://jinja.palletsprojects.com/) variable available in job templates, and the `TIO_SCHEMA_REGISTRY_SUBJECT_TEMPLATE` environment variable can also set it. See [`subject_template`](../tio_kernel/file-schema-registry.md#subject_template) for the details.

## Select a Schema Version

To request a specific version, set `schema_version` on the step:

```yaml
schema_subject: auto
schema_version: "2"
```

When `schema_version` is omitted, the registry uses its `default_version`, which defaults to `latest`. Because each file contains a single schema, `FileSchemaRegistry` ignores version selection, while other implementations can use it to select a specific version.

## Handle Missing Schemas

What happens when the registry cannot find a schema depends on its `failfast` setting:

- **`failfast: true` (default):** the registry raises `SchemaNotFoundError` and the step fails.
- **`failfast: false`:** the step continues without a schema.

See [Registries](../concepts/registries.md) for registry configuration and behavior.

## Evolve the Contract with the Data

A step's schema works as a contract for its data. When the data gains new columns, the contract can grow with it. To turn this on, set `schema_evolution: true` on an Input, Transform, or Output:

```yaml
outputs:
  - kind: SparkFileOutput
    name: save_customers
    path: .output/customers
    format: parquet
    schema_subject: auto
    schema_evolution: true
```

Evolution needs a `schema_subject`, which names the contract to evolve.

After the step runs successfully, Tiozin merges the schema of the data the step produced into the contract the registry returned, keeping backward compatibility. The merge follows the rules in [Evolve a Schema](../schemas/schema-conversions-and-evolution.md#evolve-a-schema):

- Properties in both schemas keep the contract's definition.
- New properties are added as optional, without constraints.
- Properties only in the contract are kept.

The evolved contract follows the property order of the data, at every level, and properties only in the contract come last. This is the `keep_observed_order` option described in [Evolve a Schema](../schemas/schema-conversions-and-evolution.md#evolve-a-schema).

The evolved schema becomes the step's schema, and Tiozin registers it again under the same subject. With [`FileSchemaRegistry`](../tio_kernel/file-schema-registry.md), that rewrites the subject's YAML file, as described in [How Schemas Are Stored](../tio_kernel/file-schema-registry.md#how-schemas-are-stored).

When the registry has no schema for the subject, Tiozin registers the schema of the data as the first version of the contract. A missing schema gets this far only when the registry's `failfast` is off. With `failfast` on, the step fails first, as [Handle Missing Schemas](#handle-missing-schemas) explains.

This happens on every successful run while `schema_evolution` is on. If the step fails, Tiozin registers nothing.

If the contract has no `name`, it is registered with the step's `model` as its name, as [SchemaRegistry](../concepts/registries.md#schemaregistry) describes.

## Access the Schema in Plugin Code

During `read()`, `transform()`, or `write()`, plugin code reads the resolved schema from `self.context.output_schema`. The transform below keeps only the columns the schema declares:

```python
from pyspark.sql import DataFrame
from tiozin import Schema, Transform


class SelectSchemaColumnsTransform(Transform[DataFrame]):
    def transform(self, data: DataFrame) -> DataFrame:
        schema: Schema | None = self.context.output_schema
        if schema is None:
            return data
        return data.select([field.name for field in schema.properties])
```

## Show the Resolved Schema

To confirm which schema a step picks up, set `show_schema: true` on the registry, and it prints the resolved schema after every successful lookup:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    show_schema: true
```

The registry first logs one line with the schema name and its number of properties, nested ones included:

```text
2026-04-07T03:17:01.850593Z [info] [FileSchemaRegistry] 📄 `load_customers` received schema `customers` with 6 properties
```

Right after that line, it prints the schema to the terminal as YAML:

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
# ...
```

## Store Schemas Remotely

The registry's `location` accepts a local path or any location [fsspec](https://filesystem-spec.readthedocs.io/en/latest/) reads, so schemas can live in remote storage as well:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: s3://my-bucket/schemas
```

That covers `s3://`, `gs://`, `az://`, `http://`, `https://`, `ftp://`, and `sftp://` locations. See [FileSchemaRegistry](../tio_kernel/file-schema-registry.md#remote-locations) for credentials and other storage options.

## Next Steps

- [Schema Reference](../schemas/index.md): schema structure, field types, and constraints.
- [Schema API Reference](../schemas/schema-api-reference.md): builders, queries, and schema operations.
- [Schema Conversions and Evolution](../schemas/schema-conversions-and-evolution.md): Spark and Avro conversions, schema evolution, and documentation.

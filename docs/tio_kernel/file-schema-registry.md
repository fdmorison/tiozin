# FileSchemaRegistry

Stores schemas as YAML files, one file per subject, on a local folder or any location fsspec can reach.

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
```

This is the default schema registry. Each file under `location` is a plain YAML representation of a single schema, and the filename without the `.yaml` extension is the subject. Each file follows the format described in [Schema Reference](../schemas/index.md).

## Parameters

| Property | Description | Default |
|---|---|---|
| `kind` | Plugin class name | `tio_kernel:FileSchemaRegistry` |
| `location` | Root path or URI where schema files are stored | |
| `subject_template` | Jinja template that `schema_subject: auto` resolves to | `{{org}}.{{region}}.{{domain}}.{{subdomain}}.{{layer}}.{{product}}.{{model}}` |
| `default_version` | Schema version requested when a step does not set `schema_version` | `latest` |
| `show_schema` | Print the resolved schema after each successful lookup | `false` |
| `name` | Display name for this registry instance | |
| `description` | Human-readable description | |
| Any extra key | Any key that is not a named parameter is forwarded to [fsspec](https://filesystem-spec.readthedocs.io/en/latest/) as a storage option, such as credentials or region. Collected internally into `**options` | |

Every schema registry accepts `subject_template`, `default_version`, and `show_schema`, and each one has its own section below. Options common to all registries, such as `failfast`, are listed in [Shared Registry Options](#shared-registry-options).

## How Schemas Are Stored

A lookup for the subject `tiozin.eu.ecommerce.sales.raw.storefront.customers` reads a single file:

```text
examples/schemas/tiozin.eu.ecommerce.sales.raw.storefront.customers.yaml
# → <location>/<subject>.yaml
```

So a folder of schemas looks like this:

```text
examples/schemas/
  tiozin.eu.ecommerce.sales.raw.storefront.customers.yaml
  tiozin.eu.ecommerce.sales.raw.storefront.orders.yaml
  tiozin.latam.literature.classics.raw.shakespeare.shakespeare.yaml
```

When `location` is not set, the subject is used as the path, resolved relative to the working directory.

Registering a schema serializes it back to YAML and writes it to that same path, replacing the file when it already exists. When the schema has no `name`, the file gets the step's `model` as the name, as [SchemaRegistry](../concepts/registries.md#schemaregistry) describes.

If no file matches the subject, the registry raises `SchemaNotFoundError`. With `failfast: false`, the framework logs a warning and returns `None` instead, and the step runs without a schema.

`FileSchemaRegistry` ignores the requested schema version, since each file holds exactly one schema. Backends that keep several versions of a subject use it to pick one.

## Remote Locations

`location` accepts any path or URI supported by [fsspec](https://filesystem-spec.readthedocs.io/en/latest/):

| Scheme | Example |
|---|---|
| Local path | `examples/schemas` |
| Amazon S3 | `s3://my-bucket/schemas` |
| Google Cloud Storage | `gs://my-bucket/schemas` |
| Azure Blob Storage | `az://my-container/schemas` |
| HTTP / HTTPS | `https://schemas.example.com/tiozin` |
| FTP | `ftp://host/schemas` |
| SFTP | `sftp://host/schemas` |

Remote backends need credentials and connection settings. Add each one as a key directly under `registries.schema`, and the registry forwards it unchanged to fsspec when it reads or writes a schema file. The accepted keys depend on the storage backend.

In the example below, `key`, `secret`, and `client_kwargs` are not named parameters, so they are collected into the registry's `**options` and forwarded to fsspec to authenticate against S3:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: s3://my-bucket/schemas
    key: AKIAIOSFODNN7EXAMPLE
    secret: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
    client_kwargs:
      region_name: us-east-1
```

For the full list of options per backend, see the [fsspec documentation](https://filesystem-spec.readthedocs.io/en/latest/).

## subject_template

When a step sets `schema_subject: auto`, the registry renders this template against the active job context and looks up the resulting subject. The default template builds the subject from the job's taxonomy fields:

```text
{{org}}.{{region}}.{{domain}}.{{subdomain}}.{{layer}}.{{product}}.{{model}}
```

If a project names its subjects another way, set a different template under `registries.schema` in the `tiozin.yaml` file:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    subject_template: "{{domain}}.{{layer}}.{{product}}.{{model}}"
```

With that template, `"auto"` resolves to `ecommerce.raw.storefront.customers` for the customer ingestion job. The template can use any [Jinja](https://jinja.palletsprojects.com/) variable available in [job templates](../templates.md), including the taxonomy fields `org`, `region`, `domain`, `subdomain`, `layer`, `product`, and `model`.

A step can also skip `"auto"` and write a template directly in `schema_subject`:

```yaml
inputs:
  - kind: DuckdbFileInput
    name: load_customers
    schema_subject: "{{domain}}.{{product}}.{{model}}"
```

The registry renders this value the same way before the lookup. The `TIO_SCHEMA_REGISTRY_SUBJECT_TEMPLATE` environment variable can also set `subject_template`.

## default_version

When a step does not set `schema_version`, the registry requests the version in `default_version`, which is `latest` unless the `tiozin.yaml` file sets another one:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    default_version: "2"
```

`FileSchemaRegistry` ignores the version, as [How Schemas Are Stored](#how-schemas-are-stored) explains, but backends such as [Confluent Schema Registry](https://docs.confluent.io/platform/current/schema-registry/index.html) use it to select a version of the subject. The `TIO_SCHEMA_REGISTRY_DEFAULT_VERSION` environment variable can also set it.

## show_schema

Set `show_schema: true` to print the resolved schema after every successful lookup:

```yaml
registries:
  schema:
    kind: tio_kernel:FileSchemaRegistry
    location: examples/schemas
    show_schema: true
```

The registry first logs one line with the schema name and its number of properties, nested ones included. When the schema has no `name`, the line shows the subject instead:

```bash
2026-04-07T03:17:01.850593Z [info] [FileSchemaRegistry] 📄 `load_customers` received schema `customers` with 6 properties
```

Right after that line, the registry prints the schema itself as colored YAML, straight to the terminal rather than through the logger:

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

During development, this output confirms which schema each step receives. The `TIO_SCHEMA_REGISTRY_SHOW_SCHEMA` environment variable can also set it.

## Shared Registry Options

Every registry accepts the same four options, and each one has a matching environment variable:

| Property | Description | Default | Environment variable |
|---|---|---|---|
| `readonly` | Reject write operations | `false` | `TIO_SCHEMA_REGISTRY_READONLY` |
| `cache` | Cache retrieved metadata in memory | `false` | `TIO_SCHEMA_REGISTRY_CACHE` |
| `timeout` | Request timeout in seconds | `3` | `TIO_SCHEMA_REGISTRY_TIMEOUT` |
| `failfast` | Raise `SchemaNotFoundError` when the schema is not found, or return `None` instead when `false` | `true` | `TIO_SCHEMA_REGISTRY_FAILFAST` |

A value set under `registries.schema` in the `tiozin.yaml` file takes precedence over the environment variable. See the [Environment Variable Reference](../settings/env.md) for the complete list.

## Related

- [How to Use Schemas in Jobs](../how-to/how-to-use-schemas.md)
- [Schema Reference](../schemas/index.md)
- [FileJobRegistry](file-job-registry.md)
- [Working with Registries](../extending/registry.md)

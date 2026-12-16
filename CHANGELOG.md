# Changelog

## [6.1.1](https://github.com/fdmorison/tiozin/compare/tiozin-v6.1.0...tiozin-v6.1.1) (2026-12-16)


### Bug Fixes

* **core:** Upgrade filelock to clear Dependabot security alerts ([#456](https://github.com/fdmorison/tiozin/issues/456)) ([48ba85b](https://github.com/fdmorison/tiozin/commit/48ba85b6a584e565707fdb1facd632bf29c6c12a))

## [6.1.0](https://github.com/fdmorison/tiozin/compare/tiozin-v6.0.2...tiozin-v6.1.0) (2026-12-14)


### Features

* **core-api:** Add element type and dimensions to schema vectors ([#420](https://github.com/fdmorison/tiozin/issues/420)) ([8edda87](https://github.com/fdmorison/tiozin/commit/8edda8750e72a7e6f6ab541ea596be28cfbca668))
* **core-api:** Add rename_property to rename schema properties safely ([#425](https://github.com/fdmorison/tiozin/issues/425)) ([acf8a8d](https://github.com/fdmorison/tiozin/commit/acf8a8defd66e5f3cd970a9622cecbdc6a15a10d))
* **core-api:** Add Schema builders for 128-bit, unsigned integer and vector types ([#419](https://github.com/fdmorison/tiozin/issues/419)) ([348cbe0](https://github.com/fdmorison/tiozin/commit/348cbe01967516fd1552db089c6d663b33e310ab))
* **core-api:** Add schema summary ([#429](https://github.com/fdmorison/tiozin/issues/429)) ([4d1194d](https://github.com/fdmorison/tiozin/commit/4d1194d865bd9b2458c6a4cfe162c615c9f56e63))
* **core-api:** Add type option parameters to Schema builders ([#421](https://github.com/fdmorison/tiozin/issues/421)) ([d709c95](https://github.com/fdmorison/tiozin/commit/d709c9557d181bcb8003af9a77a28dc556bcb506))
* **core-api:** Composite pattern to search and handle properties ([#433](https://github.com/fdmorison/tiozin/issues/433)) ([3552c09](https://github.com/fdmorison/tiozin/commit/3552c098874f5d02ec25fb34c16d853ce5496c5c))
* **core-api:** Create arrays from [] and [N] in property paths ([#431](https://github.com/fdmorison/tiozin/issues/431)) ([fc294ae](https://github.com/fdmorison/tiozin/commit/fc294ae9a8f5fed2b3b35aee77626c8b73cdbeb3))
* **core-api:** Create missing parents of nested schema properties ([#430](https://github.com/fdmorison/tiozin/issues/430)) ([ffa3412](https://github.com/fdmorison/tiozin/commit/ffa3412125ec15ae61611a475bb0b5c81a73bd89))
* **core-api:** Evolve step schemas with the data ([#453](https://github.com/fdmorison/tiozin/issues/453)) ([925796e](https://github.com/fdmorison/tiozin/commit/925796e2d69d0f84cfc012285edc2a8ea99f73a3))
* **core-api:** Export the schema property model as SchemaProperty ([#424](https://github.com/fdmorison/tiozin/issues/424)) ([bd90f61](https://github.com/fdmorison/tiozin/commit/bd90f61a08c3eacfcb2f5ad160c07458aa097c91))
* **core-api:** Find and classify schema fields that hold personal data ([#446](https://github.com/fdmorison/tiozin/issues/446)) ([1ffc4d5](https://github.com/fdmorison/tiozin/commit/1ffc4d566f34b49ebcf3b0fb11b3076fe8de0fe8))
* **core-api:** Find schema fields by glob pattern ([#435](https://github.com/fdmorison/tiozin/issues/435)) ([68de55b](https://github.com/fdmorison/tiozin/commit/68de55b4f2002d1d72d634c1503087cb640e6fe9))
* **core-api:** Find schema properties by their ODCS role ([#427](https://github.com/fdmorison/tiozin/issues/427)) ([de86d13](https://github.com/fdmorison/tiozin/commit/de86d136f2ebf8f3d04a39bf3ec4fff8db16d98e))
* **core-api:** Find undocumented schema fields ([#432](https://github.com/fdmorison/tiozin/issues/432)) ([4a543ad](https://github.com/fdmorison/tiozin/commit/4a543ad5bbd99db39305adc107593a66c5f76cfc))
* **core-api:** Keep the observed property order in schema evolution ([#449](https://github.com/fdmorison/tiozin/issues/449)) ([fe8a7ee](https://github.com/fdmorison/tiozin/commit/fe8a7eed145c32bb58f0af0a568f133a75c793b4))
* **core-api:** Keep the observed property order in Schema.evolve ([#451](https://github.com/fdmorison/tiozin/issues/451)) ([9a10e6d](https://github.com/fdmorison/tiozin/commit/9a10e6d0b52c780e1241e05e5b8ed549b498062a))
* **core-api:** Make numeric promotion opt-in in schema evolution ([#444](https://github.com/fdmorison/tiozin/issues/444)) ([f371f11](https://github.com/fdmorison/tiozin/commit/f371f11c416fd8e0d241b632a48d75b67dd1439b))
* **core-api:** Name registered schemas after the step model ([#452](https://github.com/fdmorison/tiozin/issues/452)) ([ce613c2](https://github.com/fdmorison/tiozin/commit/ce613c28c2bdf4e5140b02b5256368d395d0b9ad))
* **core-api:** Print a single schema property as colored YAML ([#428](https://github.com/fdmorison/tiozin/issues/428)) ([9b05413](https://github.com/fdmorison/tiozin/commit/9b05413a8eba82cc3b27376be071f9755fcce4f4))
* **core-api:** Promote integer formats in schema evolution ([#442](https://github.com/fdmorison/tiozin/issues/442)) ([227aacb](https://github.com/fdmorison/tiozin/commit/227aacb5413964fba586cf6909c6a0812efc6c1c))
* **core-api:** Promote numbers and decimals in schema evolution ([#443](https://github.com/fdmorison/tiozin/issues/443)) ([0d440d4](https://github.com/fdmorison/tiozin/commit/0d440d4f3c1d181ab5727ddc0d0fc316c9a30bd4))
* **core-api:** Recognize more personal data field names ([#447](https://github.com/fdmorison/tiozin/issues/447)) ([023c15a](https://github.com/fdmorison/tiozin/commit/023c15af650df27c89a8a4b99b33b680d23344ed))
* **core:** Add schema enums and deprecate the schema conventions module ([#416](https://github.com/fdmorison/tiozin/issues/416)) ([b5eec2d](https://github.com/fdmorison/tiozin/commit/b5eec2d8781e06ce3c954a60cf09ce7dd10e88f0))
* **core:** Add to_type to set the type of a schema property ([#418](https://github.com/fdmorison/tiozin/issues/418)) ([e37a4f3](https://github.com/fdmorison/tiozin/commit/e37a4f317ba284ace5f5869c6189324e7b2fcdfd))


### Bug Fixes

* **core-api:** Default a missing map key or value to string ([#437](https://github.com/fdmorison/tiozin/issues/437)) ([004238e](https://github.com/fdmorison/tiozin/commit/004238e283f8acec670a54082469427ccf27c23a))
* **core-api:** Default missing array items to string ([#438](https://github.com/fdmorison/tiozin/issues/438)) ([12063e3](https://github.com/fdmorison/tiozin/commit/12063e394be28df6876c98f9d7b12848e7d63f43))
* **core-api:** Default schema integers to i32 and numbers to f32 ([#423](https://github.com/fdmorison/tiozin/issues/423)) ([9b22006](https://github.com/fdmorison/tiozin/commit/9b22006eca2b7b9268101bd9d833b00c69605423))
* **core-api:** Keep primary keys required when marking fields optional ([#436](https://github.com/fdmorison/tiozin/issues/436)) ([a3105a7](https://github.com/fdmorison/tiozin/commit/a3105a7946a6199d07aeb7eb1c0856d0015e8173))
* **core-api:** Make schema property names case-sensitive ([#426](https://github.com/fdmorison/tiozin/issues/426)) ([07e62cf](https://github.com/fdmorison/tiozin/commit/07e62cf153f527464664d5fde89a96e8266c4e08))
* **core-api:** Render enums as quoted values ([#439](https://github.com/fdmorison/tiozin/issues/439)) ([b0290c8](https://github.com/fdmorison/tiozin/commit/b0290c877cdb1bcb6912a258616ccd9b5b122711))
* **core-api:** Return a LogicalType from a property's effective type ([#440](https://github.com/fdmorison/tiozin/issues/440)) ([3a944b3](https://github.com/fdmorison/tiozin/commit/3a944b3c12e3ee083f1258a6484e807a4bd6fd60))


### Documentation

* **core:** Split the schema guide into focused pages ([#434](https://github.com/fdmorison/tiozin/issues/434)) ([c2f0e37](https://github.com/fdmorison/tiozin/commit/c2f0e375686d1ea393d13f902427d84b77d1196c))

## [6.0.2](https://github.com/fdmorison/tiozin/compare/tiozin-v6.0.1...tiozin-v6.0.2) (2026-11-22)


### Bug Fixes

* **core:** Let the project .env win over shell variables ([#413](https://github.com/fdmorison/tiozin/issues/413)) ([67fb1ce](https://github.com/fdmorison/tiozin/commit/67fb1ce25e029c1d1e4d2ca5d6810b38d79974e3))

## [6.0.1](https://github.com/fdmorison/tiozin/compare/tiozin-v6.0.0...tiozin-v6.0.1) (2026-11-22)


### Bug Fixes

* **core-cli:** Run the CLI on typer releases without click ([#410](https://github.com/fdmorison/tiozin/issues/410)) ([162cd7d](https://github.com/fdmorison/tiozin/commit/162cd7d868127a20e5b5ddae151cbb019d181b87))

## [6.0.0](https://github.com/fdmorison/tiozin/compare/tiozin-v5.0.0...tiozin-v6.0.0) (2026-11-22)


### ⚠ BREAKING CHANGES

* **core:** Remove the tio_spark and tio_duckdb extras ([#403](https://github.com/fdmorison/tiozin/issues/403))
* **core:** Rewrite Schema on ODCS v3.2.0 without datacontract-cli ([#401](https://github.com/fdmorison/tiozin/issues/401))

### Features

* **core-api:** Add type shortcuts to the Schema builder ([#405](https://github.com/fdmorison/tiozin/issues/405)) ([1b8353a](https://github.com/fdmorison/tiozin/commit/1b8353a5a83bfce66e7e1127dd79aaa26a86c9a2))
* **core-api:** Choose the Spark type of Schema times ([#407](https://github.com/fdmorison/tiozin/issues/407)) ([3bdfb6b](https://github.com/fdmorison/tiozin/commit/3bdfb6b41afd413c755195ac95d410dad692cdf2))
* **core-api:** Write Schema times to any Spark version and unit ([#404](https://github.com/fdmorison/tiozin/issues/404)) ([3faaab4](https://github.com/fdmorison/tiozin/commit/3faaab43ebb5a7573428674e3d5a8b2c270b4b43))
* **core:** Rewrite Schema on ODCS v3.2.0 without datacontract-cli ([#401](https://github.com/fdmorison/tiozin/issues/401)) ([49cae06](https://github.com/fdmorison/tiozin/commit/49cae06190cc3fce06a5e0127d8cd09a2ef383e9))


### Bug Fixes

* **core-api:** Pass the schema version to schema registries ([#406](https://github.com/fdmorison/tiozin/issues/406)) ([231bebb](https://github.com/fdmorison/tiozin/commit/231bebbab3228dceebaf0b07131f882770bbcc72))
* **core-cli:** Hide library warnings during shell completion ([#409](https://github.com/fdmorison/tiozin/issues/409)) ([f0b6e92](https://github.com/fdmorison/tiozin/commit/f0b6e929d2f195c88a4a21dabf98434521ee4d40))
* **core:** Remove the tio_spark and tio_duckdb extras ([#403](https://github.com/fdmorison/tiozin/issues/403)) ([8ed089c](https://github.com/fdmorison/tiozin/commit/8ed089cdf4270a7dcb18296096ff861528fe0500))

## [5.0.0](https://github.com/fdmorison/tiozin/compare/tiozin-v4.1.2...tiozin-v5.0.0) (2026-11-20)


### ⚠ BREAKING CHANGES

* **core:** Move Spark and DuckDB families to standalone packages ([#391](https://github.com/fdmorison/tiozin/issues/391))

### Code Refactoring

* **core:** Move Spark and DuckDB families to standalone packages ([#391](https://github.com/fdmorison/tiozin/issues/391)) ([4d802d0](https://github.com/fdmorison/tiozin/commit/4d802d0696d7d7b40658c39e2d424e253f3cb1a1))

## [4.1.2](https://github.com/fdmorison/tiozin/compare/tiozin-v4.1.1...tiozin-v4.1.2) (2026-11-20)


### Bug Fixes

* **core:** Bump dependencies to resolve Dependabot security alerts ([#377](https://github.com/fdmorison/tiozin/issues/377)) ([917be88](https://github.com/fdmorison/tiozin/commit/917be8869ea3a0a0ea10cbc65f890b9aa9e281c5))

## [4.1.1](https://github.com/fdmorison/tiozin/compare/tiozin-v4.1.0...tiozin-v4.1.1) (2026-11-16)


### Bug Fixes

* **core-compose:** Keep runtime default kind out of plugin options ([#375](https://github.com/fdmorison/tiozin/issues/375)) ([9099484](https://github.com/fdmorison/tiozin/commit/90994842c2feef40e66218c350d40d611975d4a9))

## [4.1.0](https://github.com/fdmorison/tiozin/compare/tiozin-v4.0.0...tiozin-v4.1.0) (2026-11-15)


### Features

* **core:** Add catalog table lineage and OpenLineage SQL parser ([#349](https://github.com/fdmorison/tiozin/issues/349)) ([7889dc0](https://github.com/fdmorison/tiozin/commit/7889dc02577ab2b10dcca73f355d66446ff67e44))
* **tio_spark:** Add listing of nested Spark schema fields and types ([#361](https://github.com/fdmorison/tiozin/issues/361)) ([03b8faf](https://github.com/fdmorison/tiozin/commit/03b8faf9a6669f4ebde98f7e80f3eff529c14e86))
* **tio_spark:** Add merge_exclude_fields to SparkTableOutput ([#358](https://github.com/fdmorison/tiozin/issues/358)) ([16601a1](https://github.com/fdmorison/tiozin/commit/16601a12ee7c56d2364e334f2263c6ba02868a52))
* **tio_spark:** Add partition expressions to SparkTableOutput ([#362](https://github.com/fdmorison/tiozin/issues/362)) ([5301678](https://github.com/fdmorison/tiozin/commit/530167898041aa9dc34dea822f03ca4576ba9871))
* **tio_spark:** Add schema evolution to SparkTableOutput ([#355](https://github.com/fdmorison/tiozin/issues/355)) ([52834d5](https://github.com/fdmorison/tiozin/commit/52834d56d6a6e690d65692bdbec1d96e04c5bd83))
* **tio_spark:** Add SparkDeduplicateTransform ([#366](https://github.com/fdmorison/tiozin/issues/366)) ([7623ffc](https://github.com/fdmorison/tiozin/commit/7623ffc88526129bb065f125375884107d531d95))
* **tio_spark:** Add SparkTableInput for catalog table reads ([#351](https://github.com/fdmorison/tiozin/issues/351)) ([849ff9a](https://github.com/fdmorison/tiozin/commit/849ff9a26083c18f8d6a73d6885fb03908ec74db))
* **tio_spark:** Add SparkTableOutput for catalog table writes ([#350](https://github.com/fdmorison/tiozin/issues/350)) ([5fbeaeb](https://github.com/fdmorison/tiozin/commit/5fbeaeb1793855914346af2847cde49d3fa57b59))
* **tio_spark:** Add tio_spark_base extra without PySpark ([#373](https://github.com/fdmorison/tiozin/issues/373)) ([5d01056](https://github.com/fdmorison/tiozin/commit/5d0105698b2d78d8234a7084a6a92c91d66c8076))
* **tio_spark:** Add TioSparkTableWriter for lazy table writes ([#348](https://github.com/fdmorison/tiozin/issues/348)) ([981122f](https://github.com/fdmorison/tiozin/commit/981122fef6830e87ea34d382754938bab5a3e6f2))
* **tio_spark:** Add write metrics to SparkTableOutput ([#365](https://github.com/fdmorison/tiozin/issues/365)) ([f95e38f](https://github.com/fdmorison/tiozin/commit/f95e38f786c4674c0501edacf14851a31a8c1560))


### Bug Fixes

* **core-compose:** Discover families registered as top-level packages ([#372](https://github.com/fdmorison/tiozin/issues/372)) ([a85c2a9](https://github.com/fdmorison/tiozin/commit/a85c2a983d1c615a8c8a50ac5e4f4d4070f8a720))
* **core-compose:** Render merge_exclude_fields in lazy SparkTableOutput merges ([#364](https://github.com/fdmorison/tiozin/issues/364)) ([2f298bb](https://github.com/fdmorison/tiozin/commit/2f298bb7822fd81cc5bf2e5f928eac92202aead7))
* **tio_kernel:** Import Tiozin without the optional kernel dependencies ([#374](https://github.com/fdmorison/tiozin/issues/374)) ([556c37b](https://github.com/fdmorison/tiozin/commit/556c37b5092ecaf84b88b3eafb28c907887ccc88))
* **tio_spark:** Fix SparkIcebergRunner failing on startup ([#353](https://github.com/fdmorison/tiozin/issues/353)) ([fbc3630](https://github.com/fdmorison/tiozin/commit/fbc3630f23acec6371ccd5cd367341b2e61f75c1))
* **tio_spark:** Fix TioSparkTableWriter overwrite on existing Delta tables ([#352](https://github.com/fdmorison/tiozin/issues/352)) ([9d0a5ec](https://github.com/fdmorison/tiozin/commit/9d0a5ec7c5bc7c2cd79ce5d0a955b9d1e7e07a3f))
* **tio_spark:** Quote merge keys in SparkTableOutput ([#359](https://github.com/fdmorison/tiozin/issues/359)) ([9764f00](https://github.com/fdmorison/tiozin/commit/9764f00ed7c51081c7457b01c0e13bb1779a9134))
* **tio_spark:** Restrict SparkTableOutput to Iceberg and Delta formats ([#370](https://github.com/fdmorison/tiozin/issues/370)) ([c1f646f](https://github.com/fdmorison/tiozin/commit/c1f646f497e2d7c973d0df16ffd8656021d4815d))
* **tio_spark:** Support Spark Connect DataFrames in SparkRunner and Spark steps ([#347](https://github.com/fdmorison/tiozin/issues/347)) ([cc6d1cb](https://github.com/fdmorison/tiozin/commit/cc6d1cbd23db5addb3de99170d8e933e78526370))
* **tio_spark:** Support Spark Connect sessions in SparkRunner ([#344](https://github.com/fdmorison/tiozin/issues/344)) ([fe3e166](https://github.com/fdmorison/tiozin/commit/fe3e166fe31b3cedd6c7d86b4186f4531f7c4be8))

## [4.0.0](https://github.com/fdmorison/tiozin/compare/tiozin-v3.3.1...tiozin-v4.0.0) (2026-08-01)


### ⚠ BREAKING CHANGES

* **core:** Refactor the Tiozin Job, Step and Context naming model ([#340](https://github.com/fdmorison/tiozin/issues/340))

### Features

* **core-api:** Mixin for ownership fields ([#341](https://github.com/fdmorison/tiozin/issues/341)) ([d08ca95](https://github.com/fdmorison/tiozin/commit/d08ca9560882e3df2b9030de293614857820a9ca))


### Code Refactoring

* **core:** Refactor the Tiozin Job, Step and Context naming model ([#340](https://github.com/fdmorison/tiozin/issues/340)) ([457fa75](https://github.com/fdmorison/tiozin/commit/457fa75163300e98b50b05388512e7d8966be157))

## [3.3.1](https://github.com/fdmorison/tiozin/compare/tiozin-v3.3.0...tiozin-v3.3.1) (2026-08-01)


### Bug Fixes

* **core:** pass the correct kwarg to load the setting registry ([#338](https://github.com/fdmorison/tiozin/issues/338)) ([6cfc76d](https://github.com/fdmorison/tiozin/commit/6cfc76dbf20fa1e1c2470d2830706d7afa7261e5))

## [3.3.0](https://github.com/fdmorison/tiozin/compare/tiozin-v3.2.0...tiozin-v3.3.0) (2026-07-31)


### Features

* **core-api:** Add backlog producer job proxy ([#310](https://github.com/fdmorison/tiozin/issues/310)) ([474154b](https://github.com/fdmorison/tiozin/commit/474154b8d27f6c2325fa7aaf4b551b2b1dd30e08))
* **core-api:** Add role checks and runtime log levels ([#330](https://github.com/fdmorison/tiozin/issues/330)) ([95282db](https://github.com/fdmorison/tiozin/commit/95282db8e2b0e9e3209cbb6936eedd0ea68f735d))
* **core-api:** Allow quarantining pending batches ([#336](https://github.com/fdmorison/tiozin/issues/336)) ([c0f78f7](https://github.com/fdmorison/tiozin/commit/c0f78f789d1e8dce9e190a5b984bfc56c7291a87))
* **core-api:** Enable logging from a job's execution context ([#322](https://github.com/fdmorison/tiozin/issues/322)) ([eb7a301](https://github.com/fdmorison/tiozin/commit/eb7a301b2ef64c24d587c18c587e1711a0fc52ae))
* **core-api:** Process all pending batches before failing the job ([#326](https://github.com/fdmorison/tiozin/issues/326)) ([6aaac7c](https://github.com/fdmorison/tiozin/commit/6aaac7cee05dadb99d364a1c8ae41a63a1506ae6))
* **core-api:** Warn when the backlog policy does not support bookmarks ([#324](https://github.com/fdmorison/tiozin/issues/324)) ([2836602](https://github.com/fdmorison/tiozin/commit/283660229db4ed3c5350c3cbeb4b75ac19104832))
* **core-cli:** Add --bookmark option to batch commands ([#313](https://github.com/fdmorison/tiozin/issues/313)) ([2571ca2](https://github.com/fdmorison/tiozin/commit/2571ca2e325b33b6f38e9181a261189922155e77))
* **core-cli:** Enrich the batch board table ([#308](https://github.com/fdmorison/tiozin/issues/308)) ([1196e95](https://github.com/fdmorison/tiozin/commit/1196e95b0e4b839d7a3780873efdd72696796ed9))
* **core:** Add a self-generating time-ordered id type ([#288](https://github.com/fdmorison/tiozin/issues/288)) ([731601a](https://github.com/fdmorison/tiozin/commit/731601a568f85ce26a30f4eeed5c2276b0e82897))
* **core:** Add attribute options to the batch register CLI command ([#253](https://github.com/fdmorison/tiozin/issues/253)) ([c69588e](https://github.com/fdmorison/tiozin/commit/c69588e157bbccb884e3a089b81dffbd0f49eecf))
* **core:** Add batch inspection commands to the CLI ([#251](https://github.com/fdmorison/tiozin/issues/251)) ([62ccf0a](https://github.com/fdmorison/tiozin/commit/62ccf0a47bb05bdbf3c28066997616f79954a21f))
* **core:** Add batch lookup by id and fix failure count reset on replay ([#254](https://github.com/fdmorison/tiozin/issues/254)) ([edd1741](https://github.com/fdmorison/tiozin/commit/edd1741abae729120ded488ed960cb8b0e2911b0))
* **core:** Add batch source and max batches per run to jobs ([#292](https://github.com/fdmorison/tiozin/issues/292)) ([22c3cda](https://github.com/fdmorison/tiozin/commit/22c3cdabed6676b9e2784c5fd6bd119ec003e15e))
* **core:** Add batched helper ([#291](https://github.com/fdmorison/tiozin/issues/291)) ([6e5d048](https://github.com/fdmorison/tiozin/commit/6e5d048da3faaa2d7453036efbdbc238f3cfdcd0))
* **core:** Add cancel, replay, and quarantine commands to the batch CLI ([#255](https://github.com/fdmorison/tiozin/issues/255)) ([7fd0428](https://github.com/fdmorison/tiozin/commit/7fd0428ccfff9e01985cca3f80a8a369cd4a1341))
* **core:** Add Counter and Attributes types ([#289](https://github.com/fdmorison/tiozin/issues/289)) ([aef1f28](https://github.com/fdmorison/tiozin/commit/aef1f284522f74a45b063b8b6522281d339bafd4))
* **core:** Add epoch() helper ([#246](https://github.com/fdmorison/tiozin/issues/246)) ([cd5d665](https://github.com/fdmorison/tiozin/commit/cd5d665d4015538a1941e44240219395e62f11c4))
* **core:** Add JSON helpers that preserve datetimes ([#298](https://github.com/fdmorison/tiozin/issues/298)) ([ea3e9e5](https://github.com/fdmorison/tiozin/commit/ea3e9e541254dbb4b7f4824c666f4a04df28c0a0))
* **core:** Add nominal processing window to batches ([#306](https://github.com/fdmorison/tiozin/issues/306)) ([0e48d04](https://github.com/fdmorison/tiozin/commit/0e48d04883a7c7d2b21e93ec4a4d8ccbe6a110fb))
* **core:** Add replay-safe batch bookmarks helpers ([#315](https://github.com/fdmorison/tiozin/issues/315)) ([1b24e39](https://github.com/fdmorison/tiozin/commit/1b24e396e37718798b58a18c6751e58f3534b3c8))
* **core:** Add time window and defaults to batch history retrieval ([#250](https://github.com/fdmorison/tiozin/issues/250)) ([699ac01](https://github.com/fdmorison/tiozin/commit/699ac013ed86c640db0a9aa1bde94a955c9b85a9))
* **core:** Add UTC datetime helpers ([#283](https://github.com/fdmorison/tiozin/issues/283)) ([d523ea0](https://github.com/fdmorison/tiozin/commit/d523ea0d9de7f44d70068a7bf5a2da58a7bc5ae5))
* **core:** Add utilities to read the active execution context ([#273](https://github.com/fdmorison/tiozin/issues/273)) ([7963de8](https://github.com/fdmorison/tiozin/commit/7963de83d2673e44b81583a4475489c3341e9ca9))
* **core:** Batch Attributes and Bookmarks with dotted keypath support. ([#314](https://github.com/fdmorison/tiozin/issues/314)) ([7132901](https://github.com/fdmorison/tiozin/commit/71329011db89ccfae73653b7c82c42b9c22284b9))
* **core:** Carry typed batch state across executions ([#263](https://github.com/fdmorison/tiozin/issues/263)) ([4f63209](https://github.com/fdmorison/tiozin/commit/4f632096ae55e1f223d4cc41887ccb570a894b50))
* **core:** Expose qualified resource identifiers on pipeline steps and jobs ([#267](https://github.com/fdmorison/tiozin/issues/267)) ([fc2f151](https://github.com/fdmorison/tiozin/commit/fc2f151604568f157a06ed4b98105f3c3b4a74e1))
* **core:** Give jobs a cadence that aligns nominal time ([#286](https://github.com/fdmorison/tiozin/issues/286)) ([84837c8](https://github.com/fdmorison/tiozin/commit/84837c800b39493dc869c71fce5a6e96deda4227))
* **core:** Initialize batch state at the Unix epoch ([#264](https://github.com/fdmorison/tiozin/issues/264)) ([323334d](https://github.com/fdmorison/tiozin/commit/323334dcb2fad0c509d6d93d11a641e35c2517e7))
* **core:** Process job backlogs in transactional runs ([#294](https://github.com/fdmorison/tiozin/issues/294)) ([d353a36](https://github.com/fdmorison/tiozin/commit/d353a361927009f785416ac4507f33d438588281))
* **core:** Prune utility to remove empty fields ([#259](https://github.com/fdmorison/tiozin/issues/259)) ([bf4a609](https://github.com/fdmorison/tiozin/commit/bf4a6092beaca942cc6d5645712d4e299a8e03c5))
* **core:** Record the framework version that created a batch ([#312](https://github.com/fdmorison/tiozin/issues/312)) ([94e1111](https://github.com/fdmorison/tiozin/commit/94e11112a1c48d1714170b411cf44c362dbe6a75))
* **core:** Replace batch watermark with open bookmarks ([#307](https://github.com/fdmorison/tiozin/issues/307)) ([2d178d9](https://github.com/fdmorison/tiozin/commit/2d178d9eaf09b95f826f876a1afdac66c0457945))
* **core:** Roll back batch attributes on failure ([#293](https://github.com/fdmorison/tiozin/issues/293)) ([7fa5916](https://github.com/fdmorison/tiozin/commit/7fa591636353d58c13f646c63eb3146ab048d3cc))
* **core:** Separate subdomain from domain identifiers ([#269](https://github.com/fdmorison/tiozin/issues/269)) ([7405e61](https://github.com/fdmorison/tiozin/commit/7405e615f0ae16decae95d3d6be9d0fdec67f193))
* **core:** Standardize JSON and YAML date/time serialization ([#301](https://github.com/fdmorison/tiozin/issues/301)) ([5df761a](https://github.com/fdmorison/tiozin/commit/5df761a74b766d22d155db71f6704550631d8ec3))
* **core:** State and StateRegistry specification ([#239](https://github.com/fdmorison/tiozin/issues/239)) ([a174edb](https://github.com/fdmorison/tiozin/commit/a174edbe39c061b3b2b41d3002bcf0fe2cb83d60))
* **core:** Track watermarks by name in batch state ([#276](https://github.com/fdmorison/tiozin/issues/276)) ([6aed5d3](https://github.com/fdmorison/tiozin/commit/6aed5d3c9edde682676f2d6a0cafa85df7a5d0e5))
* **tio_kernel:** Add IcebergBatchRegistry  ([#260](https://github.com/fdmorison/tiozin/issues/260)) ([7725e2d](https://github.com/fdmorison/tiozin/commit/7725e2d158c265a4c2d749e9029dfdaf33480704))
* **tio_spark:** add date_fields and date_format to schema inference transform ([#237](https://github.com/fdmorison/tiozin/issues/237)) ([733d22a](https://github.com/fdmorison/tiozin/commit/733d22a08d7436f86f5bf418e7a4fd36ad2e700b))
* **tio_spark:** add has_timezone detection for timestamp strings ([#232](https://github.com/fdmorison/tiozin/issues/232)) ([7626568](https://github.com/fdmorison/tiozin/commit/7626568ff86e833d31408892749b08e9a92c883d))
* **tio_spark:** add nested field path utilities ([#227](https://github.com/fdmorison/tiozin/issues/227)) ([bc07d8f](https://github.com/fdmorison/tiozin/commit/bc07d8f21f8714f591f7dc078e1b1d4c554a56c4))
* **tio_spark:** add SparkJsonSchemaInferenceTransform ([#223](https://github.com/fdmorison/tiozin/issues/223)) ([7ec6e26](https://github.com/fdmorison/tiozin/commit/7ec6e261fc84d0a46722ac6c0f2839793944f5c0))
* **tio_spark:** enforce timestamp fields with timezone-aware parsing ([#228](https://github.com/fdmorison/tiozin/issues/228)) ([f8b326e](https://github.com/fdmorison/tiozin/commit/f8b326ee560562e457edbf06bc4c63fea5fa8b4d))


### Bug Fixes

* **core-cli:** Accept --settings-path in any command position ([#337](https://github.com/fdmorison/tiozin/issues/337)) ([759381b](https://github.com/fdmorison/tiozin/commit/759381bfda3b26f3036599f7d5f0d92681021b9f))
* **core-compose:** Log registry loading at debug level ([#331](https://github.com/fdmorison/tiozin/issues/331)) ([d6cd08e](https://github.com/fdmorison/tiozin/commit/d6cd08e5fad84bee472243b514a18f5f6039997b))
* **core:** Correct type-check imports for lineage and schema registries ([#274](https://github.com/fdmorison/tiozin/issues/274)) ([22f46d9](https://github.com/fdmorison/tiozin/commit/22f46d9eced8cc8e4f7f41bc9e82340f965a15e3))
* **core:** ensure_setup now triggers setup on property access ([#247](https://github.com/fdmorison/tiozin/issues/247)) ([e75f7cb](https://github.com/fdmorison/tiozin/commit/e75f7cb77a4d99f064800a7b6c527dd0a8c47bf7))
* **core:** Rename commitlint config to .cjs to fix ESM load error ([#258](https://github.com/fdmorison/tiozin/issues/258)) ([e86ed9c](https://github.com/fdmorison/tiozin/commit/e86ed9c1335a356f8d71c70ecd3eab4aa71b484b))
* **core:** Suppress pydantic warning that broke shell completion ([#275](https://github.com/fdmorison/tiozin/issues/275)) ([9e60f68](https://github.com/fdmorison/tiozin/commit/9e60f680611be31daf36baaa1d2a496adb4666fd))
* **tio_kernel:** correct StateStatus method names in NoOpStateRegistry ([582a1c1](https://github.com/fdmorison/tiozin/commit/582a1c1f0b45fa6e844df21e7369c370fd21e33d))
* **tio_kernel:** Correct StateStatus method names in NoOpStateRegistry ([#241](https://github.com/fdmorison/tiozin/issues/241)) ([7ca32a1](https://github.com/fdmorison/tiozin/commit/7ca32a1881ef5f37f20df3cdaa93783f724a4ac8))
* **tio_spark:** make JSON reader options reliable in schema inference transform ([#226](https://github.com/fdmorison/tiozin/issues/226)) ([1db4aab](https://github.com/fdmorison/tiozin/commit/1db4aab3f77bd6e73a4d7cd591a50429a1a9b69d))
* **tio_spark:** Preserve option values in SparkSchemaInferenceTransform ([#332](https://github.com/fdmorison/tiozin/issues/332)) ([eecbfb0](https://github.com/fdmorison/tiozin/commit/eecbfb0784019bbce1ac236dd5776533c047a723))


### Documentation

* **core:** Clarify CLI command help texts ([#271](https://github.com/fdmorison/tiozin/issues/271)) ([159b774](https://github.com/fdmorison/tiozin/commit/159b77428b362c8670a4e21a895652c9c4401c17))
* **core:** Document the batch system ([#333](https://github.com/fdmorison/tiozin/issues/333)) ([d9ca243](https://github.com/fdmorison/tiozin/commit/d9ca243713f5cdc03f430a6fb4e34e37e5c2b64d))
* **core:** Update outdated documentation ([#335](https://github.com/fdmorison/tiozin/issues/335)) ([b3d8d10](https://github.com/fdmorison/tiozin/commit/b3d8d105a5be74b95ba85daa85d2a673fdf17b8b))
* **tio_spark:** document built-in timestamp formats for auto_timestamp_fields ([#235](https://github.com/fdmorison/tiozin/issues/235)) ([419463b](https://github.com/fdmorison/tiozin/commit/419463b3ab96fd03b874ec9951fafa113b97606c))

## [3.2.0](https://github.com/fdmorison/tiozin/compare/tiozin-v3.1.0...tiozin-v3.2.0) (2026-06-01)


### Features

* **tio_kernel:** Add AwsParameterStoreSecretRegistry ([#208](https://github.com/fdmorison/tiozin/issues/208)) ([5c3c96b](https://github.com/fdmorison/tiozin/commit/5c3c96b6a53fe22837b48aa6c6f857e7a8730be8))
* **tio_kernel:** Add Google Secret Manager registry ([#222](https://github.com/fdmorison/tiozin/issues/222)) ([bfd5545](https://github.com/fdmorison/tiozin/commit/bfd5545ca7137d0a22ae4943713a9295cbe8c2b6))


### Bug Fixes

* **core:** Surface infrastructure errors during template rendering ([#210](https://github.com/fdmorison/tiozin/issues/210)) ([ed62fb3](https://github.com/fdmorison/tiozin/commit/ed62fb303f339c63c3eb635cdb2fd89a485040e4))


### Documentation

* **core:** General prose review and documentation fixes ([#220](https://github.com/fdmorison/tiozin/issues/220)) ([1dce16b](https://github.com/fdmorison/tiozin/commit/1dce16b97c8d5ce6ee62c1b1a66339ee59e592da))
* **core:** Split settings reference into focused pages ([#216](https://github.com/fdmorison/tiozin/issues/216)) ([4cd8228](https://github.com/fdmorison/tiozin/commit/4cd8228a7d91dd699f8ef4826191cc25a9e15605))

## [3.1.0](https://github.com/fdmorison/tiozin/compare/tiozin-v3.0.0...tiozin-v3.1.0) (2026-05-25)


### Features

* **core:** Support default values for plugin properties in tiozin.yaml ([#206](https://github.com/fdmorison/tiozin/issues/206)) ([6e92b92](https://github.com/fdmorison/tiozin/commit/6e92b9262c4ef9d7b5e1aebe7d686054e62109f3))


### Documentation

* **core:** Update obsolete documentation across all user-facing guides ([#205](https://github.com/fdmorison/tiozin/issues/205)) ([16511e8](https://github.com/fdmorison/tiozin/commit/16511e8986c2f3300a36f11759a3ecf945d947eb))

## [3.0.0](https://github.com/fdmorison/tiozin/compare/tiozin-v2.0.0...tiozin-v3.0.0) (2026-04-26)


### ⚠ BREAKING CHANGES

* **core:** Default treats only None as unset and is now recursive ([#201](https://github.com/fdmorison/tiozin/issues/201))
* **core:** Registry contract to allow domain-specific APIs ([#199](https://github.com/fdmorison/tiozin/issues/199))
* **core:** Add "auto" schema subject and opt-in schema lookup ([#193](https://github.com/fdmorison/tiozin/issues/193))
* **core:** Expose registries in Context ([#164](https://github.com/fdmorison/tiozin/issues/164))
* **core:** Rename core components ([#163](https://github.com/fdmorison/tiozin/issues/163))
* **core:** Reduce DAY template aliases ([#162](https://github.com/fdmorison/tiozin/issues/162))
* **core:** Simplify TiozinApp lifecycle ([#159](https://github.com/fdmorison/tiozin/issues/159))
* **core:** Add YAML utilities to tiozin.utils.io ([#158](https://github.com/fdmorison/tiozin/issues/158))
* **core:** Integrate Settings System into TiozinApp, Lifecycle, and CLI ([#151](https://github.com/fdmorison/tiozin/issues/151))
* **core:** Rename @self token to @data ([#142](https://github.com/fdmorison/tiozin/issues/142))
* **core:** ImproveTemplateDate fluent interface ([#136](https://github.com/fdmorison/tiozin/issues/136))
* **core:** Review exception model and introduce retryable support ([#135](https://github.com/fdmorison/tiozin/issues/135))
* **core:** Introduce subdomain field ([#129](https://github.com/fdmorison/tiozin/issues/129))
* **core:** Redesign Context execution model to align with Python context management ([#126](https://github.com/fdmorison/tiozin/issues/126))
* **core:** Adopt Tiozin and Tio naming across the codebase ([#125](https://github.com/fdmorison/tiozin/issues/125))

### Features

* **core:** Add "auto" schema subject and opt-in schema lookup ([#193](https://github.com/fdmorison/tiozin/issues/193)) ([b7babb9](https://github.com/fdmorison/tiozin/commit/b7babb9d76ec1a35d148337ad0ab3aaddf25ba1a))
* **core:** Add classproperty decorator and refine tioproxy internals ([#124](https://github.com/fdmorison/tiozin/issues/124)) ([c17f779](https://github.com/fdmorison/tiozin/commit/c17f779c3f7fd079344df889817fdac225994522))
* **core:** Add Context.render ([#174](https://github.com/fdmorison/tiozin/issues/174)) ([83176b7](https://github.com/fdmorison/tiozin/commit/83176b7f1cce7889c666b808e0643cadc0881e79))
* **core:** Add deterministic .env resolution order ([#110](https://github.com/fdmorison/tiozin/issues/110)) ([3827a79](https://github.com/fdmorison/tiozin/commit/3827a79e3f4b4902e78581fe83676391be1b8197))
* **core:** Add HTTP, HTTPS, FTP, and SFTP support via fsspec extras ([#155](https://github.com/fdmorison/tiozin/issues/155)) ([9ba2a86](https://github.com/fdmorison/tiozin/commit/9ba2a86f3af0dd0d99fe0062cefe1db8816cfd19))
* **core:** Add job namespace and rename step lineage method ([#175](https://github.com/fdmorison/tiozin/issues/175)) ([f7849b5](https://github.com/fdmorison/tiozin/commit/f7849b559f0e92d2929aff340f2c57f09b14749a))
* **core:** Add Open Lineage system ([#170](https://github.com/fdmorison/tiozin/issues/170)) ([ba95dae](https://github.com/fdmorison/tiozin/commit/ba95dae8207d0acac33f107b2b33338d5c91309b))
* **core:** Add RegistryProxy with template rendering ([#153](https://github.com/fdmorison/tiozin/issues/153)) ([615ffd5](https://github.com/fdmorison/tiozin/commit/615ffd59f9ba48592caaba40a73c6016092a5730))
* **core:** Add secret management system ([#166](https://github.com/fdmorison/tiozin/issues/166)) ([cbdb0ca](https://github.com/fdmorison/tiozin/commit/cbdb0ca74c4833f20f3d4de94cf1d9a9e856b14a))
* **core:** Add Setting System with Registry and Manifest ([#150](https://github.com/fdmorison/tiozin/issues/150)) ([15b0d92](https://github.com/fdmorison/tiozin/commit/15b0d9259aad4a6b82a9ee3d0534c69e2af1f625))
* **core:** Add slug to Tiozin and Context for safe SQL/filesystem identifier ([#128](https://github.com/fdmorison/tiozin/issues/128)) ([80173e1](https://github.com/fdmorison/tiozin/commit/80173e17d826994c72d61615c46133b81547b541))
* **core:** Add validate command ([#160](https://github.com/fdmorison/tiozin/issues/160)) ([ec08dcc](https://github.com/fdmorison/tiozin/commit/ec08dcc261f65edabb015a754298fcba1d6fcd58))
* **core:** Add YAML utilities to tiozin.utils.io ([#158](https://github.com/fdmorison/tiozin/issues/158)) ([31db279](https://github.com/fdmorison/tiozin/commit/31db279ca51be5c703815d088a73df268641a6d2))
* **core:** cli run accepts multiple jobs ([#161](https://github.com/fdmorison/tiozin/issues/161)) ([1065c9f](https://github.com/fdmorison/tiozin/commit/1065c9f9320f14abf2cf1b4153a976ceac6e1e77))
* **core:** Emit input dataset schemas in OpenLineage events ([#182](https://github.com/fdmorison/tiozin/issues/182)) ([455940a](https://github.com/fdmorison/tiozin/commit/455940a2ecf0b724310bd2a09b6cc80871cfcd5d))
* **core:** Enable step lineage and fix runtime bugs ([#184](https://github.com/fdmorison/tiozin/issues/184)) ([be0aef5](https://github.com/fdmorison/tiozin/commit/be0aef502bb63639f3e49b208889f03d45d037fc))
* **core:** Expose registries in Context ([#164](https://github.com/fdmorison/tiozin/issues/164)) ([4a970e9](https://github.com/fdmorison/tiozin/commit/4a970e96d9eb8aa7881a20a40920566ef998cca5))
* **core:** ImproveTemplateDate fluent interface ([#136](https://github.com/fdmorison/tiozin/issues/136)) ([1091b0f](https://github.com/fdmorison/tiozin/commit/1091b0f3f086c4ba1797ddbd627571fd37107c0d))
* **core:** Introduce dataset lineage tracking ([#171](https://github.com/fdmorison/tiozin/issues/171)) ([8f80c51](https://github.com/fdmorison/tiozin/commit/8f80c514f66bf463984301325fa932f31fc022ec))
* **core:** Introduce Schema System ([#179](https://github.com/fdmorison/tiozin/issues/179)) ([696677d](https://github.com/fdmorison/tiozin/commit/696677d9c5e760586c6a3beb5304b4b66e0350ae))
* **core:** Introduce subdomain field ([#129](https://github.com/fdmorison/tiozin/issues/129)) ([ec2e9b6](https://github.com/fdmorison/tiozin/commit/ec2e9b69ff047ffb487876e942a2bc7f22921a42))
* **core:** Strip glob and partition from lineage dataset paths ([#178](https://github.com/fdmorison/tiozin/issues/178)) ([9e9b850](https://github.com/fdmorison/tiozin/commit/9e9b850e3f7b4c9afbc10a19efad110f91a51e56))
* **tio_duckdb:** Expand DuckdbFileInput to support advanced read scenarios ([#114](https://github.com/fdmorison/tiozin/issues/114)) ([ede001f](https://github.com/fdmorison/tiozin/commit/ede001fb80e2222b866dd3d3449e33fdad0f5a24))
* **tio_duckdb:** Introduce DuckdbPostgresOutput ([#144](https://github.com/fdmorison/tiozin/issues/144)) ([a503d0e](https://github.com/fdmorison/tiozin/commit/a503d0e714b30b64668d4fa3623fa61b4a3bb3ba))
* **tio_duckdb:** Tio DuckDB provider with Runner, Inputs, Outputs, SQL Transforms, and declarative job examples ([#113](https://github.com/fdmorison/tiozin/issues/113)) ([7902b31](https://github.com/fdmorison/tiozin/commit/7902b31f32e99672fe4f9e69e09ad82ef8e017ae))
* **tio_kernel:** Add location as base directory for FileJobRegistry ([#156](https://github.com/fdmorison/tiozin/issues/156)) ([1a9c21a](https://github.com/fdmorison/tiozin/commit/1a9c21ab5aabfb4c8dcd54dc590e28e70434254c))
* **tio_spark:** Introduce provider-level proxies and SQL-first Spark pipelines ([#108](https://github.com/fdmorison/tiozin/issues/108)) ([9a33fe9](https://github.com/fdmorison/tiozin/commit/9a33fe924af5a754b110511e148ea69b71220dfa))


### Bug Fixes

* **core:** Allow [@tioproxy](https://github.com/tioproxy) to accept multiple proxies and reject stacking ([#123](https://github.com/fdmorison/tiozin/issues/123)) ([8939b7b](https://github.com/fdmorison/tiozin/commit/8939b7bf0712e3de4218fd6d0440248805a9e593))
* **core:** Enforce failfast when registries raise NotFoundError ([#200](https://github.com/fdmorison/tiozin/issues/200)) ([bfaec11](https://github.com/fdmorison/tiozin/commit/bfaec114d176bd419b986efcbc47706f68225036))
* **core:** Fix settings delegation and registry configuration ([#152](https://github.com/fdmorison/tiozin/issues/152)) ([affb94e](https://github.com/fdmorison/tiozin/commit/affb94ed215c2f86a5ef89163af1215ffebacca3))
* **core:** Template rendering in plugin setup and teardown ([#115](https://github.com/fdmorison/tiozin/issues/115)) ([6aa4d80](https://github.com/fdmorison/tiozin/commit/6aa4d802fcfc058258d1749177d2a381d3b3cf97))
* **security:** Secret leakage and run_id format ([#132](https://github.com/fdmorison/tiozin/issues/132)) ([f54fe65](https://github.com/fdmorison/tiozin/commit/f54fe65490fc498efbf25db4161b893bef27f6ce))
* **tio_spark:** Capture output schema in write() when result is not a DataFrame ([#185](https://github.com/fdmorison/tiozin/issues/185)) ([d25fa6b](https://github.com/fdmorison/tiozin/commit/d25fa6b73f6ece41256b65f6a0439fbcb618c985))


### Documentation

* Add complete ETL example and clarify state rules in tiozins guide ([#148](https://github.com/fdmorison/tiozin/issues/148)) ([aadccdd](https://github.com/fdmorison/tiozin/commit/aadccdd626fbc0015bfb5c26b2af97e23c180f58))
* Add how-to guides for OpenLineage, schemas and secrets ([#195](https://github.com/fdmorison/tiozin/issues/195)) ([8d4ce16](https://github.com/fdmorison/tiozin/commit/8d4ce162eec6d79e1414bae7653391e4f7bc8dbe))
* Add Marquez screenshot and tiozin.yaml labels to OpenLineage guide ([#196](https://github.com/fdmorison/tiozin/issues/196)) ([3875775](https://github.com/fdmorison/tiozin/commit/38757757c08394a2f847411ae25ce664293cfe30))
* Add Settings Reference ([#154](https://github.com/fdmorison/tiozin/issues/154)) ([f96c686](https://github.com/fdmorison/tiozin/commit/f96c6867273d40c75e778ff012801d2690faeda9))
* Add Template Reference ([#138](https://github.com/fdmorison/tiozin/issues/138)) ([139c1e9](https://github.com/fdmorison/tiozin/commit/139c1e92f963ba16b278e2ebe14826121375ffab))
* **core:** Add ADR 0002 about separate step type classes ([#194](https://github.com/fdmorison/tiozin/issues/194)) ([fb9b377](https://github.com/fdmorison/tiozin/commit/fb9b37721ecfaf99ae3b0b2b33a0f7acfe66d306))
* **core:** Restructure extending section ([#177](https://github.com/fdmorison/tiozin/issues/177)) ([303157b](https://github.com/fdmorison/tiozin/commit/303157b36520491b00600d6815184674f5c02bd0))
* Fix documentation inconsistencies and style issues ([#147](https://github.com/fdmorison/tiozin/issues/147)) ([e3c8538](https://github.com/fdmorison/tiozin/commit/e3c8538475df62480aa7fb4dfa83d134b6325a2f))
* Improve README and write about Tiozin Family model ([#118](https://github.com/fdmorison/tiozin/issues/118)) ([5903943](https://github.com/fdmorison/tiozin/commit/59039438dfaaab58dd336f2ae0ecf5bddc7c7926))
* Improves README and documentation index ([#133](https://github.com/fdmorison/tiozin/issues/133)) ([7b70fa3](https://github.com/fdmorison/tiozin/commit/7b70fa3ae56c3dccad974ae135ae05580e7bd862))
* Initial agent specification and test agent ([#139](https://github.com/fdmorison/tiozin/issues/139)) ([64e8583](https://github.com/fdmorison/tiozin/commit/64e85833eb251f18c0a8c053e1285c4adec1ec05))
* Introduce Object Model and refine Family Model docs ([#134](https://github.com/fdmorison/tiozin/issues/134)) ([d89f94b](https://github.com/fdmorison/tiozin/commit/d89f94b7e74e45742e5c8df08823bd0d98d474ec))
* Introduce User Guides ([#140](https://github.com/fdmorison/tiozin/issues/140)) ([da91a8e](https://github.com/fdmorison/tiozin/commit/da91a8ed64e91d6c13c8729d2665d764b5283980))
* Refine user-facing documentation ([#141](https://github.com/fdmorison/tiozin/issues/141)) ([4e947ff](https://github.com/fdmorison/tiozin/commit/4e947fffd27bf100b6b8dc2654f991284d45de89))
* Reorganize navigation structure ([#167](https://github.com/fdmorison/tiozin/issues/167)) ([486b52d](https://github.com/fdmorison/tiozin/commit/486b52df6444adba4b158be6bdd3dbd9e2618b06))
* Review and improve Tiozin Family documentation ([#120](https://github.com/fdmorison/tiozin/issues/120)) ([7553634](https://github.com/fdmorison/tiozin/commit/7553634b550193774cbb5608dfad026b8060a236))
* Review tio_duckdb and tio_spark reference pages ([#146](https://github.com/fdmorison/tiozin/issues/146)) ([65d9008](https://github.com/fdmorison/tiozin/commit/65d900889280e01a1954d30d72aaa0b1a078638b))
* Revise families extending guide ([#143](https://github.com/fdmorison/tiozin/issues/143)) ([40537ee](https://github.com/fdmorison/tiozin/commit/40537ee8767654b2ba64e70962d967d8cedd4f19))
* Split tio_kernel, tio_spark, and tio_duckdb into per-component pages ([#157](https://github.com/fdmorison/tiozin/issues/157)) ([2f0e0c7](https://github.com/fdmorison/tiozin/commit/2f0e0c7a3074c00ce52241e5e7fba43e3c9b3439))


### Code Refactoring

* **core:** Adopt Tiozin and Tio naming across the codebase ([#125](https://github.com/fdmorison/tiozin/issues/125)) ([ecbee0d](https://github.com/fdmorison/tiozin/commit/ecbee0d3f0b35ce89e683731e8e99024e72fc5a7))
* **core:** Default treats only None as unset and is now recursive ([#201](https://github.com/fdmorison/tiozin/issues/201)) ([872cbf1](https://github.com/fdmorison/tiozin/commit/872cbf19814a11f510d71bde61cf58ea1b116108))
* **core:** Integrate Settings System into TiozinApp, Lifecycle, and CLI ([#151](https://github.com/fdmorison/tiozin/issues/151)) ([b3d6831](https://github.com/fdmorison/tiozin/commit/b3d68315d00f3b4665d96efc6238fae14b0c1f52))
* **core:** Redesign Context execution model to align with Python context management ([#126](https://github.com/fdmorison/tiozin/issues/126)) ([81f79c1](https://github.com/fdmorison/tiozin/commit/81f79c1744d89bb0eb4b5418d7d6cd8987ecfb87))
* **core:** Reduce DAY template aliases ([#162](https://github.com/fdmorison/tiozin/issues/162)) ([a2e8d99](https://github.com/fdmorison/tiozin/commit/a2e8d9908ad4558581d2b85d88b1076bd3cf0bdf))
* **core:** Registry contract to allow domain-specific APIs ([#199](https://github.com/fdmorison/tiozin/issues/199)) ([c473636](https://github.com/fdmorison/tiozin/commit/c4736360bbbc2b5afa9835f1cb9e0b938cd4826c))
* **core:** Rename [@self](https://github.com/self) token to [@data](https://github.com/data) ([#142](https://github.com/fdmorison/tiozin/issues/142)) ([ccc1138](https://github.com/fdmorison/tiozin/commit/ccc11387d6f68924997b726ed76ba66c30078f18))
* **core:** Rename core components ([#163](https://github.com/fdmorison/tiozin/issues/163)) ([3fc4e5f](https://github.com/fdmorison/tiozin/commit/3fc4e5f4fad53136788bbe0533296a5ed3adeae7))
* **core:** Review exception model and introduce retryable support ([#135](https://github.com/fdmorison/tiozin/issues/135)) ([b627b75](https://github.com/fdmorison/tiozin/commit/b627b754537edc4a9ec7936dcd2f0d1ea1d523b7))
* **core:** Simplify TiozinApp lifecycle ([#159](https://github.com/fdmorison/tiozin/issues/159)) ([260c8dd](https://github.com/fdmorison/tiozin/commit/260c8dd3d38e6c2769d298c2975e4f6cf228a560))

## [2.0.0](https://github.com/fdmorison/tiozin/compare/tiozin-v1.5.0...tiozin-v2.0.0) (2026-01-26)


### ⚠ BREAKING CHANGES

* unify JobContext and StepContext into single Context ([#106](https://github.com/fdmorison/tiozin/issues/106))

### Features

* unify JobContext and StepContext into single Context ([#106](https://github.com/fdmorison/tiozin/issues/106)) ([52aa652](https://github.com/fdmorison/tiozin/commit/52aa652269a46b4a15b8659c67c7efbe9bfef624))

## [1.5.0](https://github.com/fdmorison/tiozin/compare/tiozin-v1.4.0...tiozin-v1.5.0) (2026-01-25)


### Features

* **tio_spark:** Add Spark Connect, master and Hive support to SparkRunner ([#102](https://github.com/fdmorison/tiozin/issues/102)) ([c7b0f42](https://github.com/fdmorison/tiozin/commit/c7b0f42e2c447f4fd646a2b1a3a05fd40f7084ed))


### Bug Fixes

* **security:** Disable show_locals by default and cleanup CI/CD ([#105](https://github.com/fdmorison/tiozin/issues/105)) ([6a63736](https://github.com/fdmorison/tiozin/commit/6a63736bb48a3fc8ff31cf4b427e0bf81b80c81e))
* **security:** Prevent sensitive local variables from appearing in exception tracebacks ([#104](https://github.com/fdmorison/tiozin/issues/104)) ([b9bda04](https://github.com/fdmorison/tiozin/commit/b9bda040eb860df2b1715dc324e8abc9367289f0))


### Documentation

* Sanitize Changelog ([#101](https://github.com/fdmorison/tiozin/issues/101)) ([9d63c88](https://github.com/fdmorison/tiozin/commit/9d63c88983c00178c87c02132bb9b986433c95b4))

## [1.4.0](https://github.com/fdmorison/tiozin/compare/tiozin-v1.2.2...tiozin-v1.3.0) (2026-01-22)


### Features

* **tio_spark:** Add SparkIcebergRunner ([#95](https://github.com/fdmorison/tiozin/issues/95)) ([05cae74](https://github.com/fdmorison/tiozin/commit/05cae74bf844c4f6e1a4193a53d807e699b1e9ab))

## [1.2.2](https://github.com/fdmorison/tiozin/compare/tiozin-v1.2.1...tiozin-v1.2.2) (2026-01-21)


### Note

This release was generated due to early release automation issues and does not introduce any user-facing changes.

It can be safely skipped. The next meaningful release is 1.4.0.

## [1.2.1](https://github.com/fdmorison/tiozin/compare/tiozin-v1.2.0...tiozin-v1.2.1) (2026-01-21)


### Bug Fixes

* ENV merging when building template context ([#86](https://github.com/fdmorison/tiozin/issues/86)) ([6edb301](https://github.com/fdmorison/tiozin/commit/6edb301c89b716b732d59f9eed7b4c0360cdc58e))


### Note
This release also included internal CI/CD and release automation adjustments which do not affect runtime behavior.

## [1.2.0](https://github.com/fdmorison/tiozin/compare/tiozin-v1.1.0...tiozin-v1.2.0) (2026-01-20)

### Features

* Tio Spark provider with basic Runner, Inputs, Outputs, Transforms, and declarative job examples ([#81](https://github.com/fdmorison/tiozin/issues/81)) ([8312c61](https://github.com/fdmorison/tiozin/commit/8312c613c8949cfa98384ba7903fecf38d491588))

## [1.1.0](https://github.com/fdmorison/tiozin/compare/tiozin-v1.0.0...tiozin-v1.1.0) (2026-01-18)


### Features

* Add base skeletons for Tio registries with docstrings ([#2](https://github.com/fdmorison/tiozin/issues/2)) ([48ce2ac](https://github.com/fdmorison/tiozin/commit/48ce2acbc6d8550c75b9d9ee8c1d68adc22222ee))
* Add cloud storage support to FileJobRegistry via fsspec ([#54](https://github.com/fdmorison/tiozin/issues/54)) ([b383a31](https://github.com/fdmorison/tiozin/commit/b383a314de710b1c4d49bd4ffd5b1afd0553f2d7))
* Add CombineTransform for multi-dataset operations ([#34](https://github.com/fdmorison/tiozin/issues/34)) ([b29bb09](https://github.com/fdmorison/tiozin/commit/b29bb09c77194961afee15d8363a7d98cdef5d32))
* Add JobBuilder with fluent interface ([#40](https://github.com/fdmorison/tiozin/issues/40)) ([cb82818](https://github.com/fdmorison/tiozin/commit/cb82818034b3fd4be8b2871277f212da1ed69835))
* Add plugin naming and provider policies system ([#28](https://github.com/fdmorison/tiozin/issues/28)) ([8505744](https://github.com/fdmorison/tiozin/commit/8505744308a3a666d2994141badb73d89f334736))
* Add proxy composition mechanism for executable plugins ([#56](https://github.com/fdmorison/tiozin/issues/56)) ([34a7148](https://github.com/fdmorison/tiozin/commit/34a71488d8b90257f49ad5d5009e30ce9ddd1dee))
* Add PyPI classifiers and keywords for better discoverability ([#76](https://github.com/fdmorison/tiozin/issues/76)) ([62e42b4](https://github.com/fdmorison/tiozin/commit/62e42b4c25e6b491f310c112e3a1c2e511a843be))
* Add reflection and normalization helpers ([#36](https://github.com/fdmorison/tiozin/issues/36)) ([108a80c](https://github.com/fdmorison/tiozin/commit/108a80c36049035e1ea0e107bfdf648c534d439f))
* Add tuple support to plugin template overlay system ([#62](https://github.com/fdmorison/tiozin/issues/62)) ([97ec0e3](https://github.com/fdmorison/tiozin/commit/97ec0e3790ceeaee75ebc7a9310ee950c4a26bc9))
* Add utility helper functions for default values, list conversion, and UTC timestamps ([#33](https://github.com/fdmorison/tiozin/issues/33)) ([1512dc7](https://github.com/fdmorison/tiozin/commit/1512dc745815108114bd609c5df08f9f91e2ea85))
* Added PluginFactory for plugin discovery and management ([#29](https://github.com/fdmorison/tiozin/issues/29)) ([8f54b96](https://github.com/fdmorison/tiozin/commit/8f54b96fd6ef79581e64625b979f4485bcd6c491))
* Beautiful structured logging with TiozinLogger and structlog ([#45](https://github.com/fdmorison/tiozin/issues/45)) ([a3540ad](https://github.com/fdmorison/tiozin/commit/a3540adf21b05d3081a38b14a51ad1868992fa8f))
* Define pluggable Service and Resource models for Tiozin ([#13](https://github.com/fdmorison/tiozin/issues/13)) ([193dc8e](https://github.com/fdmorison/tiozin/commit/193dc8ed83b39e403fde3c3bfec68f77f30e7101))
* Enrich templates with Jinja datetime filters ([#73](https://github.com/fdmorison/tiozin/issues/73)) ([6e99a5b](https://github.com/fdmorison/tiozin/commit/6e99a5bea0bb1336323b2e6493bcb17495a72818))
* Expose environment variables to templates ([#72](https://github.com/fdmorison/tiozin/issues/72)) ([03be590](https://github.com/fdmorison/tiozin/commit/03be590e77e66a0e19495c78aab496f4bdf33d55))
* Extend helpers to support sequences and fix proxy type hints ([#60](https://github.com/fdmorison/tiozin/issues/60)) ([d16c36d](https://github.com/fdmorison/tiozin/commit/d16c36d7bee0f368b9617edee5507f45bacbe693))
* File-based job registry with JobManifest support ([#8](https://github.com/fdmorison/tiozin/issues/8)) ([d9caf53](https://github.com/fdmorison/tiozin/commit/d9caf538445acdc2091c516437215f2df8adf640))
* Improve helpers API with deep flattening and merge semantics ([#58](https://github.com/fdmorison/tiozin/issues/58)) ([2b29844](https://github.com/fdmorison/tiozin/commit/2b29844682f57c4cfac96be760fc235481b024b4))
* Introduce layered Context model with template variables and execution proxies ([#65](https://github.com/fdmorison/tiozin/issues/65)) ([8ff61b1](https://github.com/fdmorison/tiozin/commit/8ff61b12277acb4b6eded18d05815d01f6648485))
* Introduce the plugin template overlay system ([#61](https://github.com/fdmorison/tiozin/issues/61)) ([c737fbe](https://github.com/fdmorison/tiozin/commit/c737fbe01f5131bb00f765104100fd3d3e75506d))
* Introduce TioApp the central orchestrator for pipeline execution ([#5](https://github.com/fdmorison/tiozin/issues/5)) ([ed44658](https://github.com/fdmorison/tiozin/commit/ed4465828b621ae2ce3d10773d1b04ff2e37da50))
* Make Job pluggable and add LinearJob implementation ([#35](https://github.com/fdmorison/tiozin/issues/35)) ([f9263a9](https://github.com/fdmorison/tiozin/commit/f9263a997a4bac4bfee24901fdd197c5eaac351d))
* Propagate taxonomy attributes from Job to pipeline steps ([#59](https://github.com/fdmorison/tiozin/issues/59)) ([eb34a1c](https://github.com/fdmorison/tiozin/commit/eb34a1ca426bdd26f2912e3bdbe33115b0d41c6d))
* Redesign template context with support for relative dates ([#71](https://github.com/fdmorison/tiozin/issues/71)) ([c26e79e](https://github.com/fdmorison/tiozin/commit/c26e79e2b0870b9eaeddfc50d8d058e89e5ef11f))
* Skeletons for Job, JobBuilder, Resource, RegistryFactory, Logs and Context ([#4](https://github.com/fdmorison/tiozin/issues/4)) ([9cc5869](https://github.com/fdmorison/tiozin/commit/9cc5869c65351c09ebe69bebb192f20eb8f5aec3))
* Support for Local Temporary Working directories ([#70](https://github.com/fdmorison/tiozin/issues/70)) ([d57fbd5](https://github.com/fdmorison/tiozin/commit/d57fbd5e0ebbc5e986759d95f10332287d8aa839))
* Support multiple input formats in TiozinApp.run() ([#51](https://github.com/fdmorison/tiozin/issues/51)) ([de2c6c0](https://github.com/fdmorison/tiozin/commit/de2c6c0a11cbdfe215cad82b08782528a08d1110))
* Support tia_ prefixes in provider naming policy ([#67](https://github.com/fdmorison/tiozin/issues/67)) ([44feb24](https://github.com/fdmorison/tiozin/commit/44feb243de3164ee8ad0a4288bca2efd9a7de6a5))
* Tio Framework Exceptions ([#3](https://github.com/fdmorison/tiozin/issues/3)) ([6ff0413](https://github.com/fdmorison/tiozin/commit/6ff041312838546a7661892a6e95da67ac31f49f))


### Bug Fixes

* Add missing type hints to plugin components ([#14](https://github.com/fdmorison/tiozin/issues/14)) ([eec8c17](https://github.com/fdmorison/tiozin/commit/eec8c172157821917025a849745970f805e0b915))
* Add proper exception handling for domain exceptions ([#12](https://github.com/fdmorison/tiozin/issues/12)) ([6b324c0](https://github.com/fdmorison/tiozin/commit/6b324c0624092e982d8218156d3f67664e9c1a45))
* Add pyproject.toml to release workflow trigger ([#75](https://github.com/fdmorison/tiozin/issues/75)) ([93f1eef](https://github.com/fdmorison/tiozin/commit/93f1eef2b2c449a0a6e6a754e8703a901f922d74))
* Include job name in manifest validation errors ([#37](https://github.com/fdmorison/tiozin/issues/37)) ([94b0bb7](https://github.com/fdmorison/tiozin/commit/94b0bb739163c19f039dc4828e91e47dc9a74c25))
* Preserve type hints in tioproxy decorator for IDE autocomplete ([#64](https://github.com/fdmorison/tiozin/issues/64)) ([d708b77](https://github.com/fdmorison/tiozin/commit/d708b775e80c05b1407cdf3cb85b18feef600c14))
* Registry method signatures and naming ([#52](https://github.com/fdmorison/tiozin/issues/52)) ([3d3a979](https://github.com/fdmorison/tiozin/commit/3d3a9799a771e5224d394facd29a4f4a68579baa))


### Documentation

* Add ADR-0001 defining TioKernel as the default provider ([#17](https://github.com/fdmorison/tiozin/issues/17)) ([cfe2198](https://github.com/fdmorison/tiozin/commit/cfe21987b97f7384a1c3a46bca3ea4a9846d237d))
* Add Project README ([#6](https://github.com/fdmorison/tiozin/issues/6)) ([1d925ff](https://github.com/fdmorison/tiozin/commit/1d925ff491cb9a3843bd86641ba6dfdf6dd23d93))
* Add Tio Family banner for documentation ([#46](https://github.com/fdmorison/tiozin/issues/46)) ([fcfa3c7](https://github.com/fdmorison/tiozin/commit/fcfa3c747453e6887eedf79b85ffba7cec3dc66b))
* Update Family Banner ([#47](https://github.com/fdmorison/tiozin/issues/47)) ([30cdc3b](https://github.com/fdmorison/tiozin/commit/30cdc3bc042362b05cddcf9ebe00f4ac3fd2bb80))

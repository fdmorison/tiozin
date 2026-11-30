from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, ClassVar, TypeAlias

from openlineage.client.generated.base import InputDataset, OutputDataset
from openlineage.client.generated.schema_dataset import (
    SchemaDatasetFacet,
    SchemaDatasetFacetFields,
)
from pydantic import Field

from tiozin import config
from tiozin.utils import utcnow

from ..model import Metadata
from ..schema.model import Schema, SchemaProperty
from .enums import JobType, ProcessingType, RunEventType

if TYPE_CHECKING:
    from tiozin.api import Context, Dataset

ARRAY_ELEMENT_FIELD = "_element"
MAP_KEY_FIELD = "key"
MAP_VALUE_FIELD = "value"


class LineageDataset(Metadata):
    """
    Represents a dataset in a lineage event.

    Carries the `(namespace, name)` identity and optional schema facet
    following OpenLineage naming conventions.

    https://openlineage.io/docs/spec/naming/
    """

    namespace: str | None = None
    name: str | None = None
    schema: Schema | None = None

    @classmethod
    def from_dataset(cls, dataset: Dataset) -> LineageDataset:
        return cls(
            namespace=dataset.tiozin_namespace,
            name=dataset.tiozin_name,
            schema=dataset.tiozin_schema,
        )

    def as_input(self) -> InputDataset:
        return InputDataset(
            namespace=self.namespace,
            name=self.name,
            facets=self.facets(),
        )

    def as_output(self) -> OutputDataset:
        return OutputDataset(
            namespace=self.namespace,
            name=self.name,
            facets=self.facets(),
        )

    def facets(self) -> dict:
        if self.schema is None:
            return {}

        fields = [
            self.to_facet_field(property.name, property)
            for property in self.schema.properties or []
        ]

        return {"schema": SchemaDatasetFacet(fields=fields)}

    def to_facet_field(self, name: str, property: SchemaProperty) -> SchemaDatasetFacetFields:
        """
        Converts a property to a schema facet field, with its nested fields. An
        array has one nested field named `_element`, and a map has `key` and
        `value`.
        """
        children = [(child.name, child) for child in property.properties or []]

        if property.items is not None:
            children.append((ARRAY_ELEMENT_FIELD, property.items))

        if property.map is not None:
            children.append((MAP_KEY_FIELD, property.map.key))
            children.append((MAP_VALUE_FIELD, property.map.value))

        return SchemaDatasetFacetFields(
            name=name,
            type=property.logicalType,
            description=property.description,
            fields=[
                self.to_facet_field(child_name, child)
                for child_name, child in children
                if child is not None
            ],
        )


class LineageJob(Metadata):
    QUERY: ClassVar = JobType.QUERY
    COMMAND: ClassVar = JobType.COMMAND
    DAG: ClassVar = JobType.DAG
    TASK: ClassVar = JobType.TASK
    JOB: ClassVar = JobType.JOB
    MODEL: ClassVar = JobType.MODEL

    namespace: str
    name: str
    type: JobType
    processing_type: ProcessingType
    integration: str

    @classmethod
    def from_context(cls, ctx: Context) -> LineageJob:
        return cls(
            namespace=ctx.namespace,
            name=ctx.qualified_name,
            type=JobType.JOB,
            processing_type=ProcessingType.STREAMING
            if ctx.runner and ctx.runner.streaming
            else ProcessingType.BATCH,
            integration=config.app_name.upper(),
        )


class LineageParentRun(Metadata):
    run_id: str
    name: str
    namespace: str

    @classmethod
    def from_context(cls, ctx: Context) -> LineageParentRun | None:
        if ctx.is_root:
            return None
        return cls(
            run_id=ctx.job.run_id,
            name=ctx.job.qualified_name,
            namespace=ctx.job.namespace,
        )


class LineageRunEvent(Metadata):
    """
    Tiozin's internal representation of a lineage run event.

    Captures the state of a run at a specific point in time, including job identity,
    inputs, outputs, governance tags, and optional parent context for steps.
    Backends (e.g. `OpenLineageRegistry`) convert this into their own protocol format.
    """

    START: ClassVar = RunEventType.START
    COMPLETE: ClassVar = RunEventType.COMPLETE
    FAIL: ClassVar = RunEventType.FAIL
    ABORT: ClassVar = RunEventType.ABORT

    type: RunEventType
    producer: str
    timestamp: datetime
    nominal_time: datetime
    run_id: str
    job: LineageJob
    tags: dict[str, str]
    parent: LineageParentRun | None = None
    inputs: list[LineageDataset] = Field(default_factory=list)
    outputs: list[LineageDataset] = Field(default_factory=list)

    @classmethod
    def from_context(
        cls,
        ctx: Context,
        type: RunEventType,
        inputs: list[Dataset] | None = None,
        outputs: list[Dataset] | None = None,
    ) -> LineageRunEvent:
        return cls(
            type=RunEventType(type),
            producer=config.app_identifier,
            timestamp=ctx.executed_at or utcnow(),
            nominal_time=ctx.nominal_time,
            run_id=ctx.run_id,
            job=LineageJob.from_context(ctx),
            parent=LineageParentRun.from_context(ctx),
            tags={
                tag: value
                for tag, value in {
                    "org": ctx.org,
                    "region": ctx.region,
                    "domain": ctx.domain,
                    "subdomain": ctx.subdomain,
                    "layer": ctx.layer,
                    "product": ctx.product,
                    "model": ctx.model,
                    "owner": ctx.owner,
                    "maintainer": ctx.maintainer,
                    "cost_center": ctx.cost_center,
                    **ctx.labels,
                }.items()
                if value is not None
            },
            inputs=[LineageDataset.from_dataset(d) for d in (inputs or [])],
            outputs=[LineageDataset.from_dataset(d) for d in (outputs or [])],
        )


LineageEvent: TypeAlias = LineageRunEvent

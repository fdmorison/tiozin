from typing import Any

from tiozin import Dataset, Datasets, Transform

NOT_OBSERVED = object()


class TransformStub(Transform):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.path = "./data/{{domain}}/{{layer}}"
        self.captured_setup = None
        self.captured_transform = None
        self.captured_teardown = None
        self.failure = None
        self.observed_schema = NOT_OBSERVED

    def setup(self) -> None:
        self.captured_setup = self.path

    def transform(self, data) -> Any:
        self.captured_transform = self.path

        if self.failure is not None:
            raise self.failure

        if self.observed_schema is not NOT_OBSERVED:
            self.context.output_schema = self.observed_schema

        return data

    def teardown(self) -> None:
        self.captured_teardown = self.path

    def external_datasets(self) -> Datasets:
        return Datasets(
            inputs=[Dataset.from_uri(self.path)],
            outputs=[Dataset.from_uri(self.path)],
        )

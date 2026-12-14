from unittest.mock import MagicMock

import pytest

from tests.stubs import InputStub, JobStub
from tiozin import Context, Dataset, Schema
from tiozin.api.metadata.bundle import Registries
from tiozin.api.runtime.input.proxy import InputProxy
from tiozin.exceptions import AccessViolationError


def test_proxy_should_forbid_setup_and_teardown_access():
    # Arrange
    step = InputStub(name="orders").__wrapped__
    proxy = InputProxy(step)

    # Act/Assert
    with pytest.raises(AccessViolationError):
        proxy.setup()

    with pytest.raises(AccessViolationError):
        proxy.teardown()


def test_read_should_return_dataset(job_context: Context):
    # Arrange
    step = InputStub(name="orders").__wrapped__
    proxy = InputProxy(step)

    # Act
    result = proxy.read()

    # Assert
    assert isinstance(result, Dataset)


def test_read_should_fetch_schema_from_registry(job_stub: JobStub, fake_domain: dict):
    # Arrange
    schema_registry = MagicMock()
    schema_registry.get.return_value = None
    step = InputStub(
        name="orders",
        schema_subject="acme.orders",
        schema_version="v1",
        **fake_domain,
    )

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    schema_registry.get.assert_called_with("acme.orders", "v1")


def test_proxy_should_render_templates_at_external_datasets_with_job_attributes(
    job_context: Context,
):
    """
    Verifies that path templates in external_datasets() are rendered using the active
    job context when the step does not define domain or layer itself.
    """
    step = InputStub(name="orders", domain=None, layer=None)

    # Act
    step.read()

    # Assert
    inputs = job_context.catalog.get_inputs(step)
    actual = (
        inputs[0].tiozin_namespace,
        inputs[0].tiozin_name,
    )
    expected = (
        "file",
        "data/ecommerce/raw",
    )
    assert actual == expected


def test_proxy_should_render_templates_at_external_datasets_with_step_attributes(
    job_context: Context,
):
    """
    Verifies that when a step defines its own domain and layer, those values take
    precedence over the job context when rendering path templates in external_datasets().
    """
    step = InputStub(name="orders", domain="finance", layer="trusted")

    # Act
    step.read()

    # Assert
    inputs = job_context.catalog.get_inputs([step])
    actual = (
        inputs[0].tiozin_namespace,
        inputs[0].tiozin_name,
    )
    expected = (
        "file",
        "data/finance/trusted",
    )
    assert actual == expected


def test_read_should_evolve_schema_when_evolution_is_on(job_stub: JobStub, fake_domain: dict):
    # Arrange
    contract = Schema(name="orders").integer("id", required=True, description="Order id")
    observed = Schema(name="orders").integer("id").string("status")

    schema_registry = MagicMock()
    schema_registry.get.return_value = contract

    step = InputStub(
        name="orders",
        schema_subject="acme.orders",
        schema_evolution=True,
        **fake_domain,
    )
    step.observed_schema = observed

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    expected = (
        Schema(name="orders")
        .integer("id", required=True, description="Order id")
        .string("status", required=False)
    )
    schema_registry.register.assert_called_once_with("acme.orders", expected)


def test_read_should_register_evolved_schema_in_observed_order(
    job_stub: JobStub, fake_domain: dict
):
    # Arrange
    contract = Schema(name="customers").integer("id", required=True).string("name", required=True)
    observed = Schema(name="customers").string("name").integer("id").string("email")

    schema_registry = MagicMock()
    schema_registry.get.return_value = contract

    step = InputStub(
        name="customers",
        schema_subject="acme.customers",
        schema_evolution=True,
        **fake_domain,
    )
    step.observed_schema = observed

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    expected = (
        Schema(name="customers")
        .string("name", required=True)
        .integer("id", required=True)
        .string("email", required=False)
    )
    schema_registry.register.assert_called_once_with("acme.customers", expected)


def test_read_should_register_observed_schema_when_contract_is_not_found(
    job_stub: JobStub, fake_domain: dict
):
    # Arrange
    observed = Schema(name="orders").integer("id").string("status")

    schema_registry = MagicMock()
    schema_registry.get.return_value = None

    step = InputStub(
        name="orders",
        schema_subject="acme.orders",
        schema_evolution=True,
        **fake_domain,
    )
    step.observed_schema = observed

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    expected = Schema(name="orders").integer("id").string("status")
    schema_registry.register.assert_called_once_with("acme.orders", expected)


def test_read_should_not_register_schema_when_subject_is_missing(
    job_stub: JobStub, fake_domain: dict
):
    # Arrange
    observed = Schema(name="orders").integer("id").string("status")

    schema_registry = MagicMock()

    step = InputStub(name="orders", schema_evolution=True, **fake_domain)
    step.observed_schema = observed

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    schema_registry.register.assert_not_called()


def test_read_should_not_register_schema_when_observed_schema_is_none(
    job_stub: JobStub, fake_domain: dict
):
    # Arrange
    contract = Schema(name="orders").integer("id", required=True, description="Order id")

    schema_registry = MagicMock()
    schema_registry.get.return_value = contract

    step = InputStub(
        name="orders",
        schema_subject="acme.orders",
        schema_evolution=True,
        **fake_domain,
    )
    step.observed_schema = None

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    schema_registry.register.assert_not_called()


def test_read_should_not_register_schema_when_step_fails(job_stub: JobStub, fake_domain: dict):
    # Arrange
    contract = Schema(name="orders").integer("id", required=True, description="Order id")

    schema_registry = MagicMock()
    schema_registry.get.return_value = contract

    step = InputStub(
        name="orders",
        schema_subject="acme.orders",
        schema_evolution=True,
        **fake_domain,
    )
    step.failure = RuntimeError("read failed")

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        with pytest.raises(RuntimeError, match="read failed"):
            step.read()

    # Assert
    schema_registry.register.assert_not_called()


def test_read_should_not_register_schema_when_evolution_is_off(
    job_stub: JobStub, fake_domain: dict
):
    # Arrange
    contract = Schema(name="orders").integer("id", required=True, description="Order id")
    observed = Schema(name="orders").integer("id").string("status")

    schema_registry = MagicMock()
    schema_registry.get.return_value = contract

    step = InputStub(name="orders", schema_subject="acme.orders", **fake_domain)
    step.observed_schema = observed

    # Act
    with Context.for_job(job_stub, Registries(schema=schema_registry)):
        step.read()

    # Assert
    schema_registry.register.assert_not_called()

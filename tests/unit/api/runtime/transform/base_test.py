from tests.stubs import TransformStub

# =============================================================================
# Testing Transform.to_resource_dict
# =============================================================================


def test_transform_should_expose_resource_fields(transform_stub: TransformStub):
    # Act
    result = transform_stub.to_resource_dict()

    # Assert
    actual = result
    expected = {
        "org": "acme",
        "region": "latam",
        "domain": "ecommerce",
        "subdomain": "checkout",
        "layer": "raw",
        "product": "sales",
        "model": "orders",
    }
    assert actual == expected


# =============================================================================
# Testing Transform.schema_evolution
# =============================================================================


def test_schema_evolution_should_default_to_false():
    # Act
    result = TransformStub(name="orders")

    # Assert
    assert not result.schema_evolution


def test_schema_evolution_should_be_enabled_when_requested():
    # Act
    result = TransformStub(name="orders", schema_evolution=True)

    # Assert
    assert result.schema_evolution

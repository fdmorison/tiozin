from tests.stubs import InputStub

# =============================================================================
# Testing Input.to_resource_dict
# =============================================================================


def test_input_should_expose_resource_fields(input_stub: InputStub):
    # Act
    result = input_stub.to_resource_dict()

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
# Testing Input.schema_evolution
# =============================================================================


def test_schema_evolution_should_default_to_false():
    # Act
    result = InputStub(name="orders")

    # Assert
    assert not result.schema_evolution


def test_schema_evolution_should_be_enabled_when_requested():
    # Act
    result = InputStub(name="orders", schema_evolution=True)

    # Assert
    assert result.schema_evolution

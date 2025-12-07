#!/usr/bin/env python3
"""Test script to verify Gen UI functionality."""

import asyncio
import logging
import sys

import pytest

from agent import graph


async def test_genui_integration():
    """Test the Gen UI pattern with weather data."""
    # Test configuration
    config = {
        "configurable": {
            "my_configurable_param": "test_value",
            "temperature_units": "celsius",
            "default_location": "Tokyo",
        }
    }

    # Initial state
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    # Invoke the graph
    result = await graph.ainvoke(inputs, config=config)

    # Assertions
    assert result is not None
    assert "location" in result
    assert "temperature" in result
    assert "conditions" in result
    assert "ui" in result
    assert "messages" in result

    # Check UI messages
    ui_messages = result.get("ui", [])
    assert len(ui_messages) > 0, "Should have at least one UI message"

    # Check first UI message structure
    first_ui_msg = ui_messages[0]
    assert "name" in first_ui_msg
    assert first_ui_msg["name"] == "weather"
    assert "props" in first_ui_msg

    props = first_ui_msg["props"]
    required_props = ["City", "Temperature", "Condition"]
    for prop in required_props:
        assert prop in props, f"Missing required prop: {prop}"

    # Check AIMessage content
    messages = result.get("messages", [])
    assert len(messages) > 0, "Should have at least one message"

    return result


@pytest.mark.anyio
async def test_genui_weather_component():
    """Test Gen UI weather component emission."""
    result = await test_genui_integration()

    # Verify weather data
    assert result["location"] == "Tokyo"
    assert isinstance(result["temperature"], (int, float))
    assert isinstance(result["conditions"], str)
    assert len(result["conditions"]) > 0

    # Verify UI component props
    ui_messages = result.get("ui", [])
    props = ui_messages[0]["props"]

    assert props["City"] == "Tokyo"
    assert "°C" in props["Temperature"]  # Should contain temperature unit
    assert props["Condition"] in ["sunny", "cloudy", "rainy", "snowy", "stormy"]
    assert "%" in props.get("Humidity", "")  # Humidity should have percentage
    assert "km/h" in props.get("WindSpeed", "")  # Wind speed should have unit


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    try:
        result = asyncio.run(test_genui_integration())
        # Run the pytest test as well
        asyncio.run(test_genui_weather_component())
        logging.info("✅ Gen UI test passed!")
        sys.exit(0)  # Success
    except AssertionError as e:
        logging.error(f"❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"❌ Unexpected error: {e}")
        sys.exit(1)

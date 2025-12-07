"""Integration tests for graph with Gen UI support."""

import pytest

from agent import graph


@pytest.mark.anyio
async def test_graph_with_genui_emissions():
    """Test graph invocation emits UI messages."""
    # Initial state for Gen UI graph
    inputs = {
        "messages": [],  # Start with empty messages
        "ui": [],  # Empty UI messages
        # Optional fields with defaults
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    # Configuration for the graph
    config = {
        "configurable": {
            "my_configurable_param": "test_value",
            "temperature_units": "celsius",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Verify graph returns expected state
    assert "messages" in result
    assert len(result["messages"]) > 0
    assert "ui" in result
    # UI should have emissions (at least from weather node)
    # Note: push_ui_message might update state automatically
    assert len(result["ui"]) > 0

    # Verify weather data in state
    assert "location" in result
    assert "temperature" in result
    assert "conditions" in result
    assert "weather_data" in result

    # Check that we have weather data
    assert result["location"] == "New York"  # Default location
    assert isinstance(result["temperature"], (int, float))
    assert result["conditions"] in ["sunny", "cloudy", "rainy", "snowy", "stormy"]


@pytest.mark.anyio
async def test_graph_with_fahrenheit_units():
    """Test graph with Fahrenheit temperature units."""
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "fahrenheit",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Check temperature is in Fahrenheit range (converted from Celsius)
    # Mock data in Celsius is between -5 and 35, so Fahrenheit would be 23 to 95
    assert -50 <= result["temperature"] <= 150  # Reasonable range for Fahrenheit
    assert result["weather_data"]["unit"] == "fahrenheit"


@pytest.mark.anyio
async def test_ui_message_structure():
    """Test UI messages follow LangGraph Gen UI pattern."""
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Check UI message structure
    # The UI array should contain messages from push_ui_message
    assert len(result["ui"]) > 0

    # Check first UI message has expected structure
    ui_message = result["ui"][0]
    assert "name" in ui_message
    assert ui_message["name"] == "weather"
    assert "props" in ui_message
    props = ui_message["props"]
    assert "City" in props
    assert "Temperature" in props
    assert "Condition" in props
    assert "Humidity" in props
    assert "WindSpeed" in props
    assert "Unit" in props

    # Check metadata
    assert "metadata" in ui_message
    metadata = ui_message["metadata"]
    assert "message_id" in metadata


@pytest.mark.anyio
async def test_multiple_invocations_consistent():
    """Test that multiple invocations produce consistent results."""
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
        }
    }

    # First invocation
    result1 = await graph.ainvoke(inputs, config=config)

    # Second invocation with same inputs
    result2 = await graph.ainvoke(inputs, config=config)

    # Weather data should be consistent (seeded random)
    assert result1["temperature"] == result2["temperature"]
    assert result1["conditions"] == result2["conditions"]
    assert result1["weather_data"]["humidity"] == result2["weather_data"]["humidity"]


@pytest.mark.anyio
async def test_jerusalem_weather():
    """Test Jerusalem-specific weather patterns."""
    # Test Jerusalem via state location
    inputs = {
        "messages": [],
        "ui": [],
        "location": "Jerusalem, Israel",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Verify Jerusalem data
    assert result["location"] == "Jerusalem, Israel"
    assert "jerusalem" in result["location"].lower()

    # Jerusalem should have lower humidity (dry climate)
    humidity = result["weather_data"]["humidity"]
    assert 20 <= humidity <= 70, (
        f"Jerusalem humidity {humidity}% should be between 20-70% (dry climate)"
    )

    # Temperature should be in Jerusalem range
    temp = result["temperature"]
    assert -5 <= temp <= 35, f"Jerusalem temperature {temp}°C should be realistic"

    # Conditions should be valid
    assert result["conditions"] in ["sunny", "cloudy", "rainy", "stormy", "snowy"]

    # UI message should contain Jerusalem location
    ui_message = result["ui"][0]
    assert ui_message["props"]["City"] == "Jerusalem, Israel"


@pytest.mark.anyio
async def test_jerusalem_via_context():
    """Test Jerusalem via context default_location."""
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",  # Empty in state
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
            "default_location": "Jerusalem",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Should use default_location from context
    assert result["location"] == "Jerusalem"

    # Should have Jerusalem weather patterns
    humidity = result["weather_data"]["humidity"]
    assert 20 <= humidity <= 70, (
        f"Jerusalem humidity {humidity}% should be between 20-70%"
    )


@pytest.mark.anyio
async def test_case_insensitive_jerusalem():
    """Test case insensitive Jerusalem matching."""
    test_cases = ["Jerusalem", "JERUSALEM", "jerusalem", "JeRuSaLem"]

    for location in test_cases:
        inputs = {
            "messages": [],
            "ui": [],
            "location": location,
            "temperature": 0.0,
            "conditions": "",
        }

        config = {
            "configurable": {
                "my_configurable_param": "test",
                "temperature_units": "celsius",
            }
        }

        result = await graph.ainvoke(inputs, config=config)

        # All should trigger Jerusalem-specific logic
        humidity = result["weather_data"]["humidity"]
        assert 20 <= humidity <= 70, (
            f"Case {location}: humidity {humidity}% should be 20-70% for Jerusalem"
        )

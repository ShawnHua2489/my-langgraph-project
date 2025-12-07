"""Integration tests for user input location extraction."""

import pytest
from langchain_core.messages import HumanMessage

from agent import graph


@pytest.mark.anyio
async def test_user_input_extracts_common_city():
    """Test that common city names are extracted from user input."""
    inputs = {
        "messages": [HumanMessage(content="What's the weather like in London today?")],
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

    # Should extract "London" from user message
    assert result["location"] == "London"
    assert "weather_data" in result
    assert "temperature" in result
    assert "conditions" in result


@pytest.mark.anyio
async def test_user_input_extracts_city_with_preposition():
    """Test city extraction with 'in' preposition."""
    inputs = {
        "messages": [HumanMessage(content="What's the weather in Tokyo?")],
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

    # Should extract "Tokyo" from user message
    assert result["location"] == "Tokyo"
    assert "weather_data" in result


@pytest.mark.anyio
async def test_user_greeting_uses_default_location():
    """Test that greetings don't trigger location extraction."""
    inputs = {
        "messages": [HumanMessage(content="Hello, how are you?")],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
            "default_location": "DefaultCity",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Should use default location from context, not extract "Hello"
    assert result["location"] == "DefaultCity"


@pytest.mark.anyio
async def test_user_input_with_at_preposition():
    """Test city extraction with 'at' preposition."""
    inputs = {
        "messages": [HumanMessage(content="Temperature at Berlin please")],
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

    # Should extract "Berlin" from user message
    assert result["location"] == "Berlin"


@pytest.mark.anyio
async def test_state_location_overrides_user_input():
    """Test that location in state takes precedence over user input extraction."""
    inputs = {
        "messages": [HumanMessage(content="What's the weather in Paris?")],
        "ui": [],
        "location": "PredefinedCity",  # Already set in state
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

    # Should use location from state, not extract "Paris" from message
    assert result["location"] == "PredefinedCity"


@pytest.mark.anyio
async def test_multiple_cities_in_message():
    """Test extraction when multiple cities are mentioned."""
    inputs = {
        "messages": [HumanMessage(content="Compare weather in Paris and Madrid")],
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

    # Should extract first mentioned city "Paris"
    assert result["location"] == "Paris"


@pytest.mark.anyio
async def test_no_user_message_uses_default():
    """Test that default location is used when no user message exists."""
    inputs = {
        "messages": [],  # No user message
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }

    config = {
        "configurable": {
            "my_configurable_param": "test",
            "temperature_units": "celsius",
            "default_location": "ContextDefault",
        }
    }

    result = await graph.ainvoke(inputs, config=config)

    # Should use default location from context
    assert result["location"] == "ContextDefault"


@pytest.mark.anyio
async def test_jerusalem_extraction_special_handling():
    """Test Jerusalem extraction with special weather handling."""
    inputs = {
        "messages": [HumanMessage(content="How is the weather in Jerusalem?")],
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

    # Should extract "Jerusalem" and apply special handling
    assert result["location"] == "Jerusalem"
    assert "weather_data" in result
    weather_data = result["weather_data"]

    # Jerusalem should have lower humidity (dry climate)
    humidity = weather_data["humidity"]
    assert 20 <= humidity <= 70, (
        f"Jerusalem humidity {humidity}% should be between 20-70% (dry climate)"
    )


@pytest.mark.anyio
async def test_case_insensitive_city_extraction():
    """Test that city extraction is case insensitive."""
    inputs = {
        "messages": [
            HumanMessage(content="weather in lOnDoN")  # Mixed case
        ],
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

    # Should extract "London" (proper case) even though input was "lOnDoN"
    assert result["location"] == "London"


@pytest.mark.anyio
async def test_city_not_in_common_list():
    """Test extraction of city not in common cities list."""
    inputs = {
        "messages": [
            HumanMessage(content="Weather for Springfield")  # Not in common cities list
        ],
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

    # Should extract "Springfield" (first word after weather keyword)
    assert result["location"] == "Springfield"

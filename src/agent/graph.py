"""LangGraph graph with weather node and Gen UI support.

This graph demonstrates LangGraph Generative UI (Gen UI) pattern where
nodes can emit UI component references that a frontend can render.
"""

from __future__ import annotations

import uuid
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph
from langgraph.graph.message import add_messages
from langgraph.graph.ui import AnyUIMessage, push_ui_message, ui_message_reducer
from typing_extensions import NotRequired

from agent.weather_service import get_weather_data_with_units


class AgentState(TypedDict):
    """Graph state for Gen UI with messages and UI emissions.

    This state pattern uses Annotated fields with reducers for messages and UI.
    The 'ui' field stores UI component references emitted by nodes.
    """

    messages: Annotated[Sequence[BaseMessage], add_messages]
    ui: Annotated[Sequence[AnyUIMessage], ui_message_reducer]
    # Additional state fields for weather data
    location: NotRequired[str]
    temperature: NotRequired[float]
    conditions: NotRequired[str]
    weather_data: NotRequired[dict]


class Context(TypedDict):
    """Context parameters for the agent.

    Set these when creating assistants OR when invoking the graph.
    """

    my_configurable_param: str
    # Weather configuration
    use_mock_weather: NotRequired[bool]
    weather_api_key: NotRequired[str]
    temperature_units: NotRequired[str]  # "celsius" or "fahrenheit"
    default_location: NotRequired[str]  # Default location for weather queries


async def call_model(state: AgentState, config: RunnableConfig) -> dict:
    """Process user input and extract location for weather queries.

    Args:
        state: Current graph state
        config: Runnable configuration (optional)

    Returns:
        Updated state with message and extracted location
    """
    context = config.get("configurable", {})
    config_param = context.get("my_configurable_param", "default")

    # Start with location from state if it exists
    location = state.get("location", "")
    user_message_content = ""

    # Only extract location from user message if no location is already set in state
    if not location and state.get("messages"):
        # Find the last human message
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                # Handle both string and list content formats
                content = msg.content
                if isinstance(content, list):
                    # Join list elements into a string
                    user_message_content = " ".join(str(item) for item in content)
                else:
                    user_message_content = str(content)
                break

    # Simple location extraction - look for city names in the message
    # This is a basic implementation - could be enhanced with NLP
    if user_message_content and not location:
        # Common city patterns to look for (expanded list)
        common_cities = [
            "New York",
            "London",
            "Paris",
            "Tokyo",
            "Beijing",
            "Sydney",
            "Berlin",
            "Rome",
            "Madrid",
            "Moscow",
            "Jerusalem",
            "Tel Aviv",
            "Dubai",
            "Singapore",
            "Seoul",
            "Los Angeles",
            "Chicago",
            "Toronto",
            "Shanghai",
            "Mumbai",
            "São Paulo",
            "Mexico City",
            "Cairo",
            "Bangkok",
            "Istanbul",
            "Boston",
            "San Francisco",
            "Washington",
            "Miami",
            "Las Vegas",
            "Vancouver",
            "Montreal",
            "Melbourne",
            "Brisbane",
            "Auckland",
            "Amsterdam",
            "Vienna",
            "Prague",
            "Budapest",
            "Warsaw",
            "Athens",
            "Lisbon",
            "Stockholm",
            "Oslo",
            "Helsinki",
            "Copenhagen",
            "Brussels",
            "Zurich",
            "Geneva",
            "Luxembourg",
        ]

        # Also check for common greetings/patterns that aren't locations
        common_greetings = [
            "hello",
            "hi",
            "hey",
            "good morning",
            "good afternoon",
            "good evening",
            "how are you",
            "what's up",
            "hey there",
        ]

        message_lower = user_message_content.lower()

        # Check if message is likely a greeting (not asking about weather)
        is_greeting = any(greeting in message_lower for greeting in common_greetings)

        if not is_greeting:
            # Look for city names in the message
            for city in common_cities:
                if city.lower() in message_lower:
                    location = city
                    break

            # If no common city found, try to extract location using simple heuristics
            if not location:
                words = user_message_content.strip().split()
                if len(words) >= 2:
                    # Check if message has weather-related keywords
                    weather_keywords = [
                        "weather",
                        "temperature",
                        "forecast",
                        "climate",
                        "rain",
                        "sun",
                        "snow",
                        "storm",
                        "humid",
                    ]

                    # If message contains weather keywords, take the word after "in" or "at"
                    if any(keyword in message_lower for keyword in weather_keywords):
                        for i, word in enumerate(words):
                            word_lower = word.lower().strip(".,!?")
                            if word_lower in ["in", "at", "for"] and i + 1 < len(words):
                                # Take the next word as potential location
                                location = words[i + 1].strip(".,!?")
                                break

    # If no location from state or user message, use context default
    if not location:
        location = context.get("default_location", "New York")

    message = AIMessage(
        id=str(uuid.uuid4()),
        content=f"Processing with config: {config_param}. Location: {location}",
    )

    return {
        "messages": [message],
        "location": location,
    }


async def weather(state: AgentState, config: RunnableConfig) -> dict:
    """Weather node with Gen UI emissions.

    This node demonstrates the Gen UI pattern by:
    1. Fetching weather data (mock, no LLM)
    2. Creating an AI message with weather information
    3. Emitting a UI component reference using push_ui_message()

    Args:
        state: Current graph state
        config: Configuration dictionary

    Returns:
        Updated state with weather data and UI emission
    """
    context = config.get("configurable", {})

    # Get location from state, context, or use default
    location = state.get("location")  # First try state
    if not location:
        location = context.get(
            "default_location", "New York"
        )  # Then context, then default

    # Get temperature units from context or default to celsius
    units = context.get("temperature_units", "celsius")

    # Get weather data (mock, no LLM)
    weather_data = await get_weather_data_with_units(location=location, units=units)

    # Format temperature with unit symbol for display
    unit_symbol = "°C" if weather_data["unit"] == "celsius" else "°F"
    temperature_str = f"{weather_data['temperature']}{unit_symbol}"

    # Create structured JSON data for Gen UI
    structured_data = {
        "City": location,
        "Temperature": temperature_str,
        "Condition": weather_data["conditions"],
        "Humidity": f"{weather_data['humidity']}%",
        "WindSpeed": f"{weather_data['wind_speed']} km/h",
        "Unit": weather_data["unit"],
    }

    # Create a simple AI message (not JSON)
    message = AIMessage(
        id=str(uuid.uuid4()),
        content=f"Weather information for {location}",
    )

    # Emit UI component reference with structured JSON data - this is the Gen UI pattern
    # The frontend would have a React component named "weather" that receives these props
    push_ui_message(
        "weather",  # Component name that would be defined in UI file
        structured_data,  # Structured JSON data passed to React component
        message=message,  # Associate UI with this message
    )

    return {
        "messages": [message],
        "location": location,
        "temperature": weather_data["temperature"],
        "conditions": weather_data["conditions"],
        "weather_data": weather_data,
    }


# Build the graph
workflow = StateGraph(AgentState)
workflow.add_node("call_model", call_model)
workflow.add_node("weather", weather)
workflow.add_edge("__start__", "call_model")
workflow.add_edge("call_model", "weather")
graph = workflow.compile(name="Enhanced Graph with Weather and Gen UI")

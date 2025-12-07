"""Mock weather service for Gen UI demo (no LLM)."""

import random
from typing import Any, Dict


async def get_weather_data(location: str) -> Dict[str, Any]:
    """Get mock weather data for a location.

    Args:
        location: City name or location string

    Returns:
        Dictionary with weather data including temperature, conditions, etc.
    """
    # Normalize location for case-insensitive comparison
    location_lower = location.lower()

    # Special handling for Jerusalem - Mediterranean climate
    if "jerusalem" in location_lower:
        # Jerusalem has hot dry summers and cool wet winters
        # More likely to be sunny, occasionally rainy in winter, rarely snowy
        seed = hash("jerusalem") % 1000  # Consistent seed for Jerusalem
        random.seed(seed)

        # Jerusalem weather probabilities
        conditions_weights = {
            "sunny": 70,  # Very common
            "cloudy": 15,  # Fairly common
            "rainy": 10,  # Winter rains
            "stormy": 5,  # Occasional storms
            "snowy": 0.1,  # Very rare (once every few years)
        }

        # Weighted random choice
        conditions = []
        weights = []
        for cond, weight in conditions_weights.items():
            conditions.append(cond)
            weights.append(weight)

        condition = random.choices(conditions, weights=weights, k=1)[0]

        # Jerusalem temperature ranges by condition
        temp_ranges = {
            "sunny": (18, 32),  # Warm to hot
            "cloudy": (15, 25),  # Mild
            "rainy": (8, 18),  # Cool
            "stormy": (12, 22),  # Variable
            "snowy": (-2, 5),  # Cold (very rare)
        }

        temp_min, temp_max = temp_ranges.get(condition, (15, 25))
        temperature = round(random.uniform(temp_min, temp_max), 1)

        # Jerusalem-specific humidity (lower than other places)
        humidity = random.randint(20, 70)  # Dry climate

    else:
        # Default handling for other locations
        seed = hash(location) % 1000
        random.seed(seed)

        # Mock weather conditions
        conditions = ["sunny", "cloudy", "rainy", "snowy", "stormy"]
        condition = random.choice(conditions)

        # Generate realistic temperatures based on condition (in Celsius)
        temp_ranges = {
            "sunny": (20, 35),
            "cloudy": (15, 25),
            "rainy": (10, 20),
            "snowy": (-5, 5),
            "stormy": (15, 30),
        }

        temp_min, temp_max = temp_ranges.get(condition, (15, 25))
        temperature = round(random.uniform(temp_min, temp_max), 1)

        # Default humidity
        humidity = random.randint(30, 90)

    return {
        "location": location,
        "temperature": temperature,
        "conditions": condition,
        "humidity": humidity,
        "wind_speed": round(random.uniform(0, 20), 1),
        "unit": "celsius",
    }


async def get_weather_data_with_units(
    location: str, units: str = "celsius"
) -> Dict[str, Any]:
    """Get mock weather data with specified units.

    Args:
        location: City name or location string
        units: Temperature units ("celsius" or "fahrenheit")

    Returns:
        Dictionary with weather data in specified units
    """
    data = await get_weather_data(location)

    if units == "fahrenheit":
        # Convert Celsius to Fahrenheit
        data["temperature"] = round(data["temperature"] * 9 / 5 + 32, 1)
        data["unit"] = "fahrenheit"

    return data

import pytest

from agent import graph

pytestmark = pytest.mark.anyio


@pytest.mark.langsmith
async def test_agent_simple_passthrough() -> None:
    """Test basic graph invocation with new Gen UI state structure."""
    inputs = {
        "messages": [],
        "ui": [],
        "location": "",
        "temperature": 0.0,
        "conditions": "",
    }
    config = {
        "configurable": {
            "my_configurable_param": "test_value",
        }
    }
    res = await graph.ainvoke(inputs, config=config)
    assert res is not None
    assert "messages" in res
    assert "ui" in res
    assert len(res["messages"]) > 0

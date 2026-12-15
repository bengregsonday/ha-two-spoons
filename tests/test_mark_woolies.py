"""The two_spoons.mark_woolies_ordered action."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.two_spoons.const import DOMAIN

from .conftest import API, POLL, mock_lists


def requests(aioclient_mock: AiohttpClientMocker) -> list[tuple[str, str, Any]]:
    return [
        (method.lower(), str(url).removeprefix(API), body)
        for method, url, body, _ in aioclient_mock.mock_calls
    ]


async def test_marks_the_order_placed_then_refreshes(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    lists_json: dict[str, Any],
) -> None:
    """One POST /woolies with status ordered, then the usual poll."""
    mock_lists(aioclient_mock, lists_json)
    aioclient_mock.post(
        f"{API}/woolies", json={"weekId": "w", "woolworthsStatus": "ordered", "changed": True}
    )
    await hass.services.async_call(DOMAIN, "mark_woolies_ordered", {}, blocking=True)
    assert requests(aioclient_mock) == [("post", "/woolies", {"status": "ordered"}), *POLL]


async def test_a_failure_says_so(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    lists_json: dict[str, Any],
) -> None:
    mock_lists(aioclient_mock, lists_json)
    aioclient_mock.post(f"{API}/woolies", status=500, json={"error": "internal_error"})
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "mark_woolies_ordered", {}, blocking=True)

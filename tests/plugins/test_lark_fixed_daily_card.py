import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from astrbot.core.message.message_event_result import MessageChain

PLUGIN_PATH = (
    Path(__file__).resolve().parents[2]
    / "data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py"
)


def _load_plugin_module():
    spec = importlib.util.spec_from_file_location(
        "astrbot_plugin_lark_fixed_daily_card.main",
        PLUGIN_PATH,
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DummyContext:
    def __init__(self):
        self.cron_manager = SimpleNamespace(
            add_basic_job=AsyncMock(return_value=SimpleNamespace(job_id="job-1")),
            delete_job=AsyncMock(),
        )
        self.send_message = AsyncMock(return_value=True)

    def get_config(self, umo=None):
        return {}


def test_build_message_chain_returns_single_lark_card():
    module = _load_plugin_module()
    plugin = module.Main(DummyContext())

    chain = plugin._build_message_chain()

    assert isinstance(chain, MessageChain)
    assert len(chain.chain) == 1
    component = chain.chain[0]
    assert component.data["type"] == "lark_card_json"
    assert component.data["card"]["schema"] == "2.0"
    assert component.data["card"]["body"]["elements"]


@pytest.mark.asyncio
async def test_initialize_registers_fixed_daily_job():
    module = _load_plugin_module()
    context = DummyContext()
    plugin = module.Main(context)

    await plugin.initialize()

    context.cron_manager.add_basic_job.assert_awaited_once()
    kwargs = context.cron_manager.add_basic_job.await_args.kwargs
    assert kwargs["cron_expression"] == module.CRON_EXPRESSION
    assert kwargs["enabled"] is True
    assert kwargs["persistent"] is False


@pytest.mark.asyncio
async def test_send_daily_card_uses_fixed_target_umo():
    module = _load_plugin_module()
    context = DummyContext()
    plugin = module.Main(context)

    await plugin._send_daily_card()

    context.send_message.assert_awaited_once()
    args = context.send_message.await_args.args
    assert args[0] == module.TARGET_UMO
    assert isinstance(args[1], MessageChain)

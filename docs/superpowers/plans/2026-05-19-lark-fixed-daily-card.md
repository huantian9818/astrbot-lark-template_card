# Lark Fixed Daily Card Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a minimal AstrBot plugin that sends a fixed Feishu card to `lark:GroupMessage:oc_b26158a34c738f335375eceaf50842ec` every day at `09:00`.

**Architecture:** Build a standalone plugin under `data/plugins/astrbot_plugin_lark_fixed_daily_card/` with hard-coded constants for schedule, target UMO, and card text. The plugin registers one basic cron job on startup, sends one `lark_card_json(...)` message chain on each run, and removes the job on termination.

**Tech Stack:** Python, AstrBot plugin SDK, AstrBot cron manager, pytest, ruff

---

### Task 1: Add Focused Plugin Tests

**Files:**
- Create: `tests/plugins/test_lark_fixed_daily_card.py`
- Test: `tests/plugins/test_lark_fixed_daily_card.py`

- [ ] **Step 1: Write the failing test file**

```python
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
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```bash
uv run pytest tests/plugins/test_lark_fixed_daily_card.py -q
```

Expected:

```text
FAIL ... No such file or directory: .../data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py
```

### Task 2: Add Plugin Metadata And Implementation

**Files:**
- Create: `data/plugins/astrbot_plugin_lark_fixed_daily_card/metadata.yaml`
- Create: `data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py`
- Test: `tests/plugins/test_lark_fixed_daily_card.py`

- [ ] **Step 1: Create plugin metadata**

```yaml
name: astrbot_plugin_lark_fixed_daily_card
display_name: AstrBot Lark Fixed Daily Card
desc: Send a fixed Feishu card to a fixed group every day at 09:00.
short_desc: Fixed daily Feishu card sender.
version: 1.0.0
author: moennan
repo: https://github.com/yourname/astrbot_plugin_lark_fixed_daily_card
support_platforms:
  - lark
astrbot_version: ">=4.9.2,<5"
```

- [ ] **Step 2: Create the minimal plugin implementation**

```python
from __future__ import annotations

from datetime import datetime

from astrbot.api import logger, star
from astrbot.api.all import MessageChain, lark_card_json


CRON_EXPRESSION = "0 9 * * *"
TARGET_UMO = "lark:GroupMessage:oc_b26158a34c738f335375eceaf50842ec"
CARD_TITLE = "AstrBot Daily Notification"
CARD_BODY = "This is the fixed daily card from AstrBot."


class Main(star.Star):
    def __init__(self, context: star.Context) -> None:
        super().__init__(context)
        self._job_id = ""

    async def initialize(self) -> None:
        logger.info("%s loaded", self.name)
        await self._remove_registered_job()
        await self._register_job()

    async def terminate(self) -> None:
        await self._remove_registered_job()

    async def _register_job(self) -> None:
        cron_mgr = self.context.cron_manager
        if cron_mgr is None:
            logger.warning("%s skipped: cron manager is not available", self.name)
            return

        job = await cron_mgr.add_basic_job(
            name=f"{self.name}_fixed_daily_card",
            cron_expression=CRON_EXPRESSION,
            handler=self._send_daily_card,
            description="Send the fixed daily Lark card",
            enabled=True,
            persistent=False,
        )
        self._job_id = job.job_id

    async def _remove_registered_job(self) -> None:
        cron_mgr = self.context.cron_manager
        if not self._job_id or cron_mgr is None:
            return

        try:
            await cron_mgr.delete_job(self._job_id)
        except Exception:
            logger.debug("Failed to delete cron job %s", self._job_id)
        finally:
            self._job_id = ""

    def _build_message_chain(self) -> MessageChain:
        timestamp = datetime.now().isoformat(timespec="seconds")
        chain = MessageChain()
        chain.chain.append(
            lark_card_json(
                {
                    "schema": "2.0",
                    "body": {
                        "elements": [
                            {"tag": "markdown", "content": f"**{CARD_TITLE}**"},
                            {"tag": "markdown", "content": CARD_BODY},
                            {
                                "tag": "markdown",
                                "content": f"`sent_at: {timestamp}`",
                            },
                        ]
                    },
                }
            )
        )
        return chain

    async def _send_daily_card(self) -> bool:
        chain = self._build_message_chain()
        return await self.context.send_message(TARGET_UMO, chain)
```

- [ ] **Step 3: Run the tests to verify they pass**

Run:

```bash
uv run pytest tests/plugins/test_lark_fixed_daily_card.py -q
```

Expected:

```text
3 passed
```

### Task 3: Format, Lint, And Manual Smoke Verification

**Files:**
- Modify: `data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py`
- Modify: `tests/plugins/test_lark_fixed_daily_card.py`

- [ ] **Step 1: Format the new files**

Run:

```bash
ruff format data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py tests/plugins/test_lark_fixed_daily_card.py
```

Expected:

```text
1 file reformatted, 1 file left unchanged
```

- [ ] **Step 2: Lint the new files**

Run:

```bash
ruff check data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py tests/plugins/test_lark_fixed_daily_card.py
```

Expected:

```text
All checks passed!
```

- [ ] **Step 3: Re-run the focused test file after formatting**

Run:

```bash
uv run pytest tests/plugins/test_lark_fixed_daily_card.py -q
```

Expected:

```text
3 passed
```

- [ ] **Step 4: Manual smoke trigger in AstrBot runtime**

Temporarily replace:

```python
CRON_EXPRESSION = "0 9 * * *"
```

with:

```python
CRON_EXPRESSION = "*/1 * * * *"
```

Then run:

```bash
uv run main.py
```

Expected:

```text
Plugin loads successfully and one Lark card is delivered within one minute.
```

After manual verification, restore:

```python
CRON_EXPRESSION = "0 9 * * *"
```

- [ ] **Step 5: Final verification**

Run:

```bash
ruff format data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py tests/plugins/test_lark_fixed_daily_card.py
ruff check data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py tests/plugins/test_lark_fixed_daily_card.py
uv run pytest tests/plugins/test_lark_fixed_daily_card.py -q
```

Expected:

```text
Formatting stable, lint clean, tests passing.
```

## Self-Review

- Spec coverage: plugin directory, fixed schedule, fixed UMO, fixed card payload, cleanup, and verification are all covered by Tasks 1-3.
- Placeholder scan: no TBD/TODO markers remain.
- Type consistency: `CRON_EXPRESSION`, `TARGET_UMO`, `_build_message_chain()`, and `_send_daily_card()` use the same names across tasks.

## Notes

- This workspace is not currently a Git repository, so this plan intentionally omits commit steps.
- If `uv` is unavailable in the active shell, install it or run the equivalent project-local command before executing the test steps.

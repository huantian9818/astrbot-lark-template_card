# Lark Fixed Daily Card Plugin Design

## Summary

Create a new AstrBot plugin that sends a fixed Feishu/Lark card to a fixed group every day at `09:00`.

The plugin will:

- register a daily cron job during plugin initialization
- send a Schema 2.0 Lark card to the fixed target UMO `lark:GroupMessage:oc_b26158a34c738f335375eceaf50842ec`
- keep all schedule and content values as code constants
- clean up its registered job on plugin termination

## Goals

- Provide the smallest possible working plugin for daily scheduled card delivery
- Reuse AstrBot's built-in cron manager and Lark card helper
- Avoid any runtime configuration, commands, or WebUI setup

## Non-Goals

- No user commands to create or edit schedules
- No persistent custom configuration page
- No multi-group support
- No dynamic content fetching
- No OpenAPI changes

## Chosen Approach

Use a standalone plugin under `data/plugins/astrbot_plugin_lark_fixed_daily_card/` that follows the existing scheduled sender example, but removes all command/config complexity.

Why this approach:

- It matches existing AstrBot plugin patterns
- It keeps risk low by relying on `cron_manager.add_basic_job(...)`
- It keeps the first version easy to inspect and modify

## Plugin Structure

The plugin will contain:

- `metadata.yaml`
- `main.py`

`metadata.yaml` will declare a Lark-only plugin and compatible AstrBot version range.

`main.py` will define:

- fixed constants for cron expression, target UMO, card title, and card body
- a `Main(star.Star)` plugin class
- `initialize()` to register the cron job
- `terminate()` to delete the cron job if present
- a private async handler that builds and sends the card

## Scheduling Design

The cron expression will be hard-coded as:

```text
0 9 * * *
```

This means the plugin should trigger once per day at `09:00` according to AstrBot's scheduler environment.

The plugin will register a `basic` cron job through `self.context.cron_manager.add_basic_job(...)`.

The job will be non-persistent because the plugin can recreate it on startup. This keeps the implementation simple and avoids duplicate state management.

## Message Delivery Design

The target session will be hard-coded as:

```text
lark:GroupMessage:oc_b26158a34c738f335375eceaf50842ec
```

The plugin will send the card through:

```python
await self.context.send_message(TARGET_UMO, chain)
```

The message chain will contain exactly one Lark card component produced by `lark_card_json(...)`.

## Card Payload Design

The card will use Lark Schema 2.0 and contain:

- a title block
- a body markdown block
- a footer line that includes the send timestamp

The initial content is intentionally fixed in code so the plugin can be deployed without any additional dependencies or configuration workflow.

## Lifecycle And State

The plugin will keep only one in-memory `job_id` field.

Startup behavior:

- log plugin load
- remove any previously tracked in-memory job before re-registering
- attempt to register the cron job once
- if registration fails, log the error and leave the plugin loaded

Shutdown behavior:

- attempt to delete the registered job
- swallow cleanup failures with debug logging

Because all settings are constants, no plugin KV storage is needed.

## Error Handling

Registration failures:

- log an error
- do not crash the plugin process

Send failures:

- log the exception with stack trace
- allow the next scheduled run to continue normally

Missing cron manager:

- log a warning and skip registration

## Testing Plan

Implementation verification will use two stages:

1. local functional verification by temporarily changing the cron expression to a high-frequency test value such as `*/1 * * * *`
2. final restore to `0 9 * * *` before completion

Expected validation:

- plugin loads without import errors
- cron job registers successfully
- one scheduled trigger sends one card to the target Lark group

## Files To Be Added

- `data/plugins/astrbot_plugin_lark_fixed_daily_card/metadata.yaml`
- `data/plugins/astrbot_plugin_lark_fixed_daily_card/main.py`

## Risks

- The target group UMO is hard-coded; if the group or bot mapping changes, delivery will fail until the constant is updated
- Card sending requires the Lark bot to keep the required card permissions enabled
- Scheduler timing depends on the runtime timezone of the AstrBot process

## Rollout Notes

This design assumes the current workspace is not a Git repository, so the spec can be written locally but cannot be committed here unless the project is moved into a Git worktree first.

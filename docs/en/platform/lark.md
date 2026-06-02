# Connecting to Lark

## Supported Message Types

> Version v4.15.0.

| Message Type | Receive Support | Send Support | Notes |
| --- | --- | --- | --- |
| Text | Yes | Yes | |
| Image | Yes | Yes | |
| Voice | No | Yes | |
| Video | No | Yes | |
| File | No | Yes | |

Proactive message push: Supported.

Streaming output: Supported. You must enable the `Create and update cards (cardkit:card:write)` permission for your app in the Lark Developer Console.

The Lark client version must be >= 7.20. Lower versions only display the title and an upgrade prompt.

## Creating a Bot

Lark supports two setup methods: one-click QR creation in AstrBot, or manually creating a custom enterprise app in the Lark Developer Console.

### Option 1: One-click QR Creation

AstrBot version requirement: >= 4.25.0.

Open the AstrBot management panel, click `Bots` in the left sidebar, click `+ Create Bot`, and select `lark`.

Under `Creation Method`, select `One-click QR Creation`, choose the China or international edition as needed, then scan the QR code with the Lark mobile app and confirm. After creation succeeds, AstrBot automatically fills in the app's `app_id`, `app_secret`, and domain configuration.

> [!IMPORTANT]
> After an app is created through QR scanning, group chats receive only messages that @ mention the bot or messages triggered by a wake prefix such as `/` by default. If you need the bot to receive all group messages, enable the additional permissions in the Lark Developer Console.
>
> Replace `<APP_ID>` in the URL below with your Lark app ID, then open it to jump to the permission enablement page:
>
> To find the App ID, go back to AstrBot's `Bots` page, find the Lark bot you just created, click `Edit`, and check the dialog that opens.
>
> ```text
> https://open.feishu.cn/app/<APP_ID>/auth?q=contact:contact.base:readonly,im:message.p2p_msg:readonly,im:message.group_at_msg:readonly,im:message:send,im:message,im:message:send_as_bot,im:resource:upload,im:resource,cardkit:card:write,im:message.group_at_msg:readonly,im:message.group_msg&op_from=openapi&token_type=tenant
> ```

After QR creation succeeds, continue checking the event subscription, permissions, version release, and group installation steps below.

### Option 2: Manual Creation

Navigate to the [Developer Console](https://open.feishu.cn/app) and create a custom enterprise application.

![Create Custom Enterprise Application](https://files.astrbot.app/docs/source/images/lark/image.png)

Add the Bot capability to your application.

![Add Bot Capability](https://files.astrbot.app/docs/source/images/lark/image-1.png)

Click on "Credentials & Basic Info" to obtain your app_id and app_secret.

![Get app_id and app_secret](https://files.astrbot.app/docs/source/images/lark/image-4.png)

## Configuring AstrBot

1. Access the AstrBot management panel
2. Click on `Bots` in the left sidebar
3. In the right panel, click `+ Create Bot`
4. Select `lark`
5. If you want AstrBot to create the app for you, select `One-click QR Creation` and complete the scan. If you already created the app yourself, select `Manual Creation`

Fill in the configuration fields as follows:

- ID: Choose any identifier to distinguish between different messaging platform instances
- Enable: Check this option
- app_id: The app_id you obtained earlier
- app_secret: The app_secret you obtained earlier

For the domain field, if you're using Lark China, keep the default value. If you're using Lark International, set it to `https://open.larksuite.com`. If you're using a self-hosted enterprise Lark instance, enter your Lark instance's domain.

For the subscription method, `socket` uses a long connection subscription approach, while `webhook` sends events to your developer server and requires a public server. Generally, `socket` is recommended. However, if you're using Lark International or a self-hosted Lark instance, choose `webhook`. The subsequent configuration steps will differ accordingly.

If you selected the `webhook` method, navigate to the Lark Developer Console, click on "Events & Callbacks," then "Encryption Policy," and fill in the Encrypt Key. While not mandatory, AstrBot takes your data security seriously, so we strongly recommend setting this up. After filling it in, copy the `Encrypt Key` and `Verification Token` to the corresponding `encrypt_key` and `verification_token` fields in AstrBot's configuration.

Click `Save`.

## Setting up Callbacks and Permissions

The following steps vary depending on the subscription method you selected above. Please proceed to the corresponding section based on your choice.

### `socket` Long Connection Method

Next, click on "Events & Callbacks," select "Receive events using long connection," and click Save. **If the previous step didn't start successfully, you won't be able to save here.**

![Configure Events & Callbacks](https://files.astrbot.app/docs/source/images/lark/image-6.png)

### `webhook` Send Events to Developer Server Method

> [!TIP]
> To make better use of this method, please refer to [Unified Webhook Mode](/en/use/unified-webhook.md#how-to-use-unified-webhook-mode) for the necessary configuration.

After clicking `Save`, the bot card will display "View Webhook URL." Click to view and copy the callback URL.

![](https://files.astrbot.app/docs/source/images/lark/webhook.png)

Next, return to Lark's Events & Callbacks page, click "Event Configuration," select "Send events to developer server," enter the callback URL you just copied as the "Request URL," and click Save. If everything is correct, no errors will appear.

### Setting up Events

After completing the event configuration in the previous step, click "Add Event," navigate to "Messages & Groups," scroll down to find `Receive Message`, and add it.

![Add Event](https://files.astrbot.app/docs/source/images/lark/image-7.png)

Click to enable the following permissions.

![Enable Permissions](https://files.astrbot.app/docs/source/images/lark/image-8.png)

Then click the `Save` button at the top.

Next, click on "Permission Management," click "Enable Permissions," and enter `im:message:send,im:message,im:message:send_as_bot`. Add the filtered permissions.

Enter `im:resource:upload,im:resource` again to enable image upload permissions.

If you want to use the bot in group chats, additionally enable `im:message.group_at_msg:readonly` and `im:message.group_msg`.

> [!TIP]
> Apps created through one-click QR creation are suitable for @ mentions and wake-prefix triggers by default. To receive every group message, make sure `im:message.group_msg` is enabled. You can also use the permission URL above to quickly open the corresponding page.

If you want to use streaming output, additionally enable `Create and update cards (cardkit:card:write)`.

The final set of permissions should look like this:

![Final Permissions](https://files.astrbot.app/docs/source/images/lark/image-11.png)

## Sending New Cards From Plugins

### What Changed

This change exposes the Lark adapter's new-card sending capability to plugins and business code instead of keeping it internal-only.

1. `astrbot/core/platform/sources/lark/lark_event.py` now recognizes three public Lark card payloads in the normal message sending path:
   - `lark_card_json`: send a schema 2.0 card
   - `lark_card_template`: send a template card
   - `lark_interactive_content`: pass raw `interactive` content through directly
2. `astrbot/api/platform/lark.py` adds three helper constructors:
   - `lark_card_json(...)`
   - `lark_card_template(...)`
   - `lark_interactive_content(...)`
3. `astrbot/api/platform/__init__.py` and `astrbot/api/all.py` now export these helpers, so plugins may import them explicitly or use `from astrbot.api.all import *`.
4. Existing Lark reasoning cards, streaming cards, and ordinary text/image/file sending remain compatible.

### What This Enables

Plugins no longer need to call the Lark SDK directly or build low-level requests by hand. They can now send:

- schema 2.0 cards
- template cards created in the Lark console
- raw `interactive` content as a low-level escape hatch

### Before You Start

Please confirm the following before writing the plugin:

1. If you want to send `lark_card_json`, your Lark app must have `cardkit:card:write`
2. If you want to send `lark_card_template`, the template must be published and visible to the current app
3. If the card contains interactive actions and you need callback handling, make sure `card.action.trigger` is configured in event subscriptions

### Step 1: Import the Helpers

You may import them explicitly:

```python
from astrbot.api.platform import lark_card_json, lark_card_template
```

Or simply use:

```python
from astrbot.api.all import *
```

### Step 2: Send a Schema 2.0 Card

Minimal example:

```python
from astrbot.api.all import *

@filter.command("lark_card_demo")
async def lark_card_demo(self, event: AstrMessageEvent):
    yield event.chain_result(
        [
            lark_card_json(
                {
                    "schema": "2.0",
                    "body": {
                        "elements": [
                            {
                                "tag": "markdown",
                                "content": "**AstrBot Lark Card Demo**",
                            },
                            {
                                "tag": "markdown",
                                "content": "This is a new Lark card sent from a plugin.",
                            },
                        ]
                    },
                }
            )
        ]
    )
```

The sending flow is:

1. The plugin calls `lark_card_json(...)`
2. AstrBot recognizes the public Lark card protocol
3. AstrBot creates the card resource through CardKit
4. AstrBot sends an `interactive` message that references the created card

### Step 3: Send a Template Card

Minimal example:

```python
from astrbot.api.all import *

@filter.command("lark_template_card_demo")
async def lark_template_card_demo(self, event: AstrMessageEvent):
    yield event.chain_result(
        [
            lark_card_template(
                "your_template_id",
                template_version_name="1.0.0",
                template_variable={
                    "title": "AstrBot Template Card Demo",
                    "content": "Hello from AstrBot",
                },
            )
        ]
    )
```

The sending flow is:

1. The plugin calls `lark_card_template(...)`
2. AstrBot builds the `interactive` content from template id, version, and variables
3. AstrBot sends the template card message directly

### Step 4: Pass Raw Interactive Content Through

If you already have the full `interactive` content, you may pass it through directly:

```python
from astrbot.api.all import *

@filter.command("lark_raw_card_demo")
async def lark_raw_card_demo(self, event: AstrMessageEvent):
    yield event.chain_result(
        [
            lark_interactive_content(
                {
                    "type": "template",
                    "data": {
                        "template_id": "your_template_id",
                    },
                }
            )
        ]
    )
```

This is useful for quick validation or as a fallback when Lark expands the `interactive` structure in the future.

### Local Minimal Example Plugins

This repository now includes two minimal local demo plugins:

- `data/plugins/lark_card_demo`
- `data/plugins/lark_template_card_demo`

Keep these directories locally, reload the plugin or restart AstrBot, then send `/lark_card_demo` or `/lark_template_card_demo` to verify the behavior.

### Common Issues

`template is not visible to app`
: The template is not published, or it has not been made visible to the current Lark app

`Failed to create card content`
: Usually means the card template, template variables, or card structure does not match Lark's requirements

Permission errors when sending `lark_card_json`
: Check whether the app already has `cardkit:card:write`

A single `MessageChain` contains both ordinary text and a card
: The current behavior is to send ordinary content first, then send the card, preserving the original chain order

The plugin is triggered on a non-Lark platform
: These helpers are Lark-specific capabilities, so it is recommended to check `event.get_platform_name() == "lark"` in the plugin

## Creating a Version

Create a new version.

![Create Version](https://files.astrbot.app/docs/source/images/lark/image-2.png)

Fill in the version number, update notes, and visibility scope, then click Save and confirm the release.

## Adding the Bot to a Group

Open the Lark app (the web version doesn't support adding bots), enter a group chat, click the button in the upper right corner → Group Bots → Add Bot.

Search for the bot you just created. For example, if you created the `AstrBot` bot as shown in this tutorial:

![Add Bot](https://files.astrbot.app/docs/source/images/lark/image-9.png)

## 🎉 All Done!

Send a `/help` command in the group, and the bot will respond.

![Success](https://files.astrbot.app/docs/source/images/lark/image-13.png)

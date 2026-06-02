# 接入飞书

## 支持的基本消息类型

> 版本 v4.15.0。

| 消息类型 | 是否支持接收 | 是否支持发送 | 备注 |
| --- | --- | --- | --- |
| 文本 | 是 | 是 | |
| 图片 | 是 | 是 | |
| 语音 | 否 | 是 | |
| 视频 | 否 | 是 | |
| 文件 | 否 | 是 | |

主动消息推送：支持。

流式输出：支持。需要在飞书开发者后台为应用开通 `创建与更新卡片(cardkit:card:write)` 权限。

飞书客户端版本需 >= 7.20。低版本客户端将只显示标题和升级提示。

## 创建机器人

飞书（Lark）支持两种创建方式：在 AstrBot 中扫码一键创建，或在飞书开发者后台手动创建企业自建应用。

### 方式一：扫码一键创建

需要版本 >4.25.0。

进入 AstrBot 管理面板，点击左边栏 `机器人`，然后点击 `+ 创建机器人`，选择 `lark(飞书)`。

在 `选择创建方式` 中选择 `扫码一键创建`，按需选择国内版或海外版，然后使用手机飞书扫描页面中的二维码并确认。创建成功后，AstrBot 会自动写入该应用的 `app_id`、`app_secret` 和域名配置。

> [!IMPORTANT]
> 通过扫码方式创建后，群聊下默认仅会接收 @ 机器人和通过唤醒前缀（例如 `/`）触发的消息。如果你希望机器人接收群聊中的所有消息，需要前往飞书开发者后台为应用开通额外权限。
>
> 可以将下面链接中的 `<APP_ID>` 替换为你的飞书应用 App ID 后打开，一键进入权限开通页：
>
> App ID 获取方式：回到 AstrBot 的 `机器人` 页，找到刚刚创建的飞书机器人，点击 `编辑`，弹出的对话框中可以看到 App ID。
>
> ```text
> https://open.feishu.cn/app/<APP_ID>/auth?q=contact:contact.base:readonly,im:message.p2p_msg:readonly,im:message.group_at_msg:readonly,im:message:send,im:message,im:message:send_as_bot,im:resource:upload,im:resource,cardkit:card:write,im:message.group_at_msg:readonly,im:message.group_msg&op_from=openapi&token_type=tenant
> ```

扫码创建完成后，建议继续检查后文的事件订阅、权限、版本发布和拉入群组步骤。

### 方式二：手动创建

前往 [开发者后台](https://open.feishu.cn/app) ，创建企业自建应用。

![创建企业自建应用](https://files.astrbot.app/docs/source/images/lark/image.png)

添加应用能力——机器人。

![添加应用能力](https://files.astrbot.app/docs/source/images/lark/image-1.png)

点击凭证与基础信息，获取 app_id 和 app_secret。

![获取 app_id 和 app_secret](https://files.astrbot.app/docs/source/images/lark/image-4.png)

## 配置 AstrBot

1. 进入 AstrBot 的管理面板
2. 点击左边栏 `机器人`
3. 然后在右边的界面中，点击 `+ 创建机器人` 
4. 选择 `lark(飞书)`
5. 如果使用扫码一键创建，选择 `扫码一键创建` 并完成扫码；如果使用自己创建的企业自建应用，选择 `手动创建`

弹出的配置项填写：

- ID(id)：随意填写，用于区分不同的消息平台实例。
- 启用(enable): 勾选。
- app_id: 获取的 app_id
- app_secret: 获取的 app_secret

对于 domain，如果您使用国内版飞书，保持默认即可；如果您正在用国际版飞书，请设置为 `https://open.larksuite.com`；如果您使用企业自部署飞书，请填写您的飞书实例的域名。

对于订阅方式，`socket` 代表使用「长连接」订阅方式，`webhook` 代表「将事件发送至开发者服务器」的订阅方式，后者需要您拥有公网服务器。一般来说使用 `socket` 即可，如果您使用国际版飞书或者企业自部署飞书，请选择 `webhook`。相应地，接下来的配置也会有所不同。

如果您选择了 `webhook` 方式，选择了之后，前往飞书的开发者后台，点击事件与回调，点击加密策略，填写 Encrypt Key。这不是必须的，AstrBot 十分注重你的数据安全，所以请务必填写。填写后复制 `Encrypt Key` 和 `Verification Token` 到 AstrBot 配置的 `encrypt_key` 和 `verification_token` 处。

点击 `保存`。

## 设置回调和权限

对于上面选择的订阅方式，接下来的步骤有所不同，请你根据实际选择的方式，跳转到对应的章节。

### `socket` 长连接方式

接下来，点击事件与回调，使用长连接接收事件，点击保存。**如果上一步没有成功启动，那么这里将无法保存。**

![设置事件与回调](https://files.astrbot.app/docs/source/images/lark/image-6.png)

### `webhook` 将事件发送至开发者服务器方式

> [!TIP]
> 为了更好地使用这种方式，请先参考 [统一 Webhook 模式](/use/unified-webhook.html) 做好相关配置。

在点击 `保存` 后，机器人卡片会显示「查看 Webhook 链接」，点击查看，复制回调 URL。

![](https://files.astrbot.app/docs/source/images/lark/webhook.png)

接下来，回到飞书的事件与回调页，点击「事件配置」，选择「将事件发送至开发者服务器」，将“请求地址”填写为刚刚复制的回调 URL，点击保存。如果一切无误将不会报错。

### 设置事件

上一步事件配置完成后，点击添加事件，消息与群组，下拉找到 `接收消息`，添加。

![添加事件](https://files.astrbot.app/docs/source/images/lark/image-7.png)

点击开通以下权限。

![开通权限](https://files.astrbot.app/docs/source/images/lark/image-8.png)

再点击上面的`保存`按钮。

接下来，点击权限管理，点击开通权限，输入 `im:message,im:message:send_as_bot`。添加筛选到的权限。

再次输入 `im:resource:upload,im:resource` 开通上传图片相关的权限。

如果需要在群聊里使用，请额外开通 `im:message.group_at_msg:readonly` 和 `im:message.group_msg` 权限。

> [!TIP]
> 扫码一键创建的应用默认适合 @ 机器人和唤醒前缀触发。如果要接收群聊所有消息，请确认已经开通 `im:message.group_msg`。你也可以使用上文提供的权限开通链接快速进入对应页面。

如果需要使用流式输出，请额外开通 `创建与更新卡片(cardkit:card:write)` 权限。

最终开通的权限如下图：

![最终开通的权限](https://files.astrbot.app/docs/source/images/lark/image-11.png)

## 插件发送新版卡片

### 这次改动做了什么

这次改动把飞书适配器中原本只供内部使用的新版卡片发送能力开放给了插件和业务代码。

1. `astrbot/core/platform/sources/lark/lark_event.py` 现在会在普通消息发送链路中识别三种公开的飞书卡片协议：
   - `lark_card_json`：发送新版 Schema 2.0 卡片
   - `lark_card_template`：发送模板卡片
   - `lark_interactive_content`：直接透传原始 `interactive` content
2. `astrbot/api/platform/lark.py` 增加了三个 helper：
   - `lark_card_json(...)`
   - `lark_card_template(...)`
   - `lark_interactive_content(...)`
3. `astrbot/api/platform/__init__.py` 和 `astrbot/api/all.py` 已经导出了这些 helper，因此插件可以显式导入，也可以直接使用 `from astrbot.api.all import *`
4. 原有的飞书 reasoning 卡片、流式卡片、普通文本/图片/文件发送逻辑保持兼容

### 这有什么作用

插件层不需要直接调用飞书 SDK，也不需要自己拼装底层请求，就可以直接发送新版飞书卡片。

现在插件侧支持三种方式：

- 直接发送新版 Schema 2.0 卡片 JSON
- 发送飞书后台已创建好的模板卡片
- 直接透传 `interactive` 消息内容，作为更底层的兜底能力

### 使用前准备

在开始写插件前，请先确认下面几点：

1. 如果你要发送 `lark_card_json`，飞书应用需要开通 `cardkit:card:write`
2. 如果你要发送 `lark_card_template`，模板必须已经发布，并且对当前飞书应用可见
3. 如果卡片里有交互按钮并且需要回调处理，请确保事件订阅中已经配置 `card.action.trigger`

### 第一步：导入 helper

你可以显式导入：

```python
from astrbot.api.platform import lark_card_json, lark_card_template
```

也可以直接使用：

```python
from astrbot.api.all import *
```

### 第二步：发送 Schema 2.0 卡片

最小示例：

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
                                "content": "**AstrBot 飞书卡片示例**",
                            },
                            {
                                "tag": "markdown",
                                "content": "这是一张由插件发送的新版飞书卡片。",
                            },
                        ]
                    },
                }
            )
        ]
    )
```

发送链路如下：

1. 插件调用 `lark_card_json(...)`
2. AstrBot 识别这是公开的飞书卡片协议
3. AstrBot 通过 CardKit 创建卡片资源
4. AstrBot 再发送一条引用该卡片的 `interactive` 消息

### 第三步：发送模板卡片

最小示例：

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

发送链路如下：

1. 插件调用 `lark_card_template(...)`
2. AstrBot 将模板 ID、版本号和变量组装成 `interactive` 消息内容
3. AstrBot 直接发送模板卡片消息

### 第四步：透传原始 interactive content

如果你已经准备好了完整的 `interactive` content，也可以直接透传：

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

这个能力适合做快速验证，或者在飞书后续扩展 `interactive` 内容结构时作为兜底方案使用。

### 本地最小示例插件

当前仓库里已经提供了两个最小示例插件：

- `data/plugins/lark_card_demo`
- `data/plugins/lark_template_card_demo`

将对应目录保留在本地，重载插件或重启 AstrBot 后，即可分别通过 `/lark_card_demo` 和 `/lark_template_card_demo` 直接验证发送效果。

### 常见问题

`template is not visible to app`
: 模板没有发布，或者模板没有授权给当前飞书应用

`Failed to create card content`
: 通常表示卡片模板、模板变量或卡片结构不符合飞书要求，需要回到飞书开发者后台检查模板状态和字段定义

发送 `lark_card_json` 失败并提示权限问题
: 请检查飞书应用是否已经开通 `cardkit:card:write`

同一条 `MessageChain` 中同时包含普通文本和卡片
: 当前实现会先发送普通消息，再发送卡片，保持原有消息链顺序

非飞书平台触发了飞书卡片插件
: 这些 helper 是飞书专属能力，建议在插件里先判断 `event.get_platform_name() == "lark"`

## 创建版本

创建版本。

![创建版本](https://files.astrbot.app/docs/source/images/lark/image-2.png)

填写版本号，更新说明，可见范围后点击保存，确认发布。

## 拉入机器人到群组

进入飞书 APP（网页版飞书无法添加机器人），点进群聊，点击右上角按钮->群机器人->添加机器人。

搜索刚刚创建的机器人的名字。比如教程创建了 `AstrBot` 机器人：

![添加机器人](https://files.astrbot.app/docs/source/images/lark/image-9.png)

## 🎉 大功告成

在群内发送一个 `/help` 指令，机器人将做出响应。

![成功](https://files.astrbot.app/docs/source/images/lark/image-13.png)

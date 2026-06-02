from __future__ import annotations

from astrbot.api.message_components import Json


def lark_card_json(card: dict) -> Json:
    """Create a public Json component for sending a Feishu schema 2.0 card."""
    return Json(
        data={
            "type": "lark_card_json",
            "card": card,
        }
    )


def lark_card_template(
    template_id: str,
    *,
    template_version_name: str = "",
    template_variable: dict | None = None,
) -> Json:
    """Create a public Json component for sending a Feishu template card."""
    data: dict = {
        "type": "lark_card_template",
        "template_id": template_id,
    }
    if template_version_name:
        data["template_version_name"] = template_version_name
    if template_variable is not None:
        data["template_variable"] = template_variable
    return Json(data=data)


def lark_interactive_content(content: dict | str) -> Json:
    """Create a public Json component for sending raw Feishu interactive content."""
    return Json(
        data={
            "type": "lark_interactive_content",
            "content": content,
        }
    )

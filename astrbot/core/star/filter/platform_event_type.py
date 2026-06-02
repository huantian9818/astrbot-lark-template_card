from astrbot.core.config import AstrBotConfig
from astrbot.core.platform.astr_message_event import AstrMessageEvent

from . import HandlerFilter


class PlatformEventTypeFilter(HandlerFilter):
    def __init__(self, platform_event_type: str) -> None:
        self.platform_event_type = str(platform_event_type or "").strip()

    def filter(self, event: AstrMessageEvent, cfg: AstrBotConfig) -> bool:
        if not self.platform_event_type:
            return False
        return event.get_platform_event_type() == self.platform_event_type

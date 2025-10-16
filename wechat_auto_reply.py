"""简单的微信自动回复脚本。

使用 itchat 扫码登录个人微信号后，对好友消息进行自动回复。
可以通过命令行参数配置默认回复内容以及针对特定好友的个性化回复。
"""

from __future__ import annotations

import argparse
import json
import logging
import signal
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict

import itchat
from itchat.content import TEXT


@dataclass
class AutoReplyConfig:
    """存储自动回复所需的配置。"""

    default_reply: str = "我暂时无法及时回复，有事请留言～"
    friend_replies: Dict[str, str] = field(default_factory=dict)
    hot_reload: bool = False


class AutoReplyBot:
    """封装 itchat 自动回复逻辑。"""

    def __init__(self, config: AutoReplyConfig) -> None:
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self._register_handlers()

    # 注册消息处理器
    def _register_handlers(self) -> None:
        @itchat.msg_register(TEXT, isFriendChat=True, isGroupChat=False)
        def _(msg):  # noqa: D401
            """处理好友文本消息。"""

            return self.handle_friend_message(msg)

    def handle_friend_message(self, msg) -> str:
        """根据消息内容生成回复。"""

        nickname = msg.get("User", {}).get("RemarkName") or msg.get("User", {}).get("NickName") or "好友"
        text = msg.get("Text", "")
        self.logger.info("收到来自 %s 的消息：%s", nickname, text)

        reply = self._resolve_reply(nickname=nickname, text=text)
        self.logger.info("自动回复 %s：%s", nickname, reply)
        return reply

    def _resolve_reply(self, *, nickname: str, text: str) -> str:
        """根据配置返回适合的回复内容。"""

        # 优先匹配个性化回复
        personalized = self.config.friend_replies.get(nickname)
        if personalized:
            return personalized.format(nickname=nickname, text=text)

        return self.config.default_reply.format(nickname=nickname, text=text)

    def run(self) -> None:
        """登录微信并保持运行。"""

        itchat.auto_login(hotReload=self.config.hot_reload)
        self.logger.info("登录成功，开始监听好友消息……")
        itchat.run()


def load_friend_replies(path: Path) -> Dict[str, str]:
    """从 JSON 文件加载好友个性化回复。"""

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("好友回复配置文件必须是一个对象（key-value）")

    replies: Dict[str, str] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError("好友回复配置中的键和值都必须为字符串")
        replies[key] = value
    return replies


def parse_args(argv: list[str]) -> AutoReplyConfig:
    parser = argparse.ArgumentParser(description="微信自动回复机器人")
    parser.add_argument(
        "--default-reply",
        default="我暂时无法及时回复，有事请留言～",
        help="默认自动回复文本，支持 {nickname} 和 {text} 占位符",
    )
    parser.add_argument(
        "--friend-replies",
        type=Path,
        help="好友个性化回复配置文件（JSON）",
    )
    parser.add_argument(
        "--hot-reload",
        action="store_true",
        help="开启 itchat 热登录，重启脚本后无需再次扫码（有效期有限）",
    )

    args = parser.parse_args(argv)

    friend_replies: Dict[str, str] = {}
    if args.friend_replies:
        friend_replies = load_friend_replies(args.friend_replies)

    return AutoReplyConfig(
        default_reply=args.default_reply,
        friend_replies=friend_replies,
        hot_reload=args.hot_reload,
    )


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    setup_logging()

    config = parse_args(argv)
    bot = AutoReplyBot(config)

    def handle_exit(signum, _frame):  # noqa: ANN001
        logging.info("收到退出信号 %s，正在退出……", signum)
        itchat.logout()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)

    bot.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())

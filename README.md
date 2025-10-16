# 微信自动回复机器人

这是一个使用 Python 和 [itchat](https://github.com/littlecodersh/ItChat) 构建的简易微信自动回复脚本，只需扫码登录即可开始工作。

## 功能特性

- 扫码登录个人微信号，无需公众号资质。
- 为所有好友统一回复默认消息。
- 通过外部 JSON 配置文件为特定好友设置个性化回复。
- 控制台日志输出收到的消息与发送的回复，便于调试与扩展。

## 环境要求

- Python 3.9 及以上版本。
- 能够正常访问微信网页版的网络环境（与官方限制一致）。

## 快速开始

1. **安装依赖**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows 请使用 .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

2. **编写个性化回复（可选）**

   若需要为某些好友设置专属回复，可以参考仓库中的 `friend_replies.sample.json` 创建一个配置文件：

   ```json
   {
     "好友备注或昵称": "你好！我现在不方便接电话，稍后联系你。",
     "另一个好友": "在开会，稍后回复。"
   }
   ```

3. **运行脚本**

   ```bash
   python wechat_auto_reply.py \
     --default-reply "我暂时无法及时回复，有事请留言～" \
     --friend-replies friend_replies.json \
     --hot-reload
   ```

   参数说明：

   - `--default-reply`：未命中特定好友时的统一回复内容，支持占位符 `{nickname}` 与 `{text}`。
   - `--friend-replies`：个性化回复配置文件的路径（JSON），键为好友昵称或备注，值为要回复的文本。
   - `--hot-reload`：开启 itchat 的热加载，重启脚本后无需重新扫码（有效期约 24 小时）。

4. **扫码登录**

   首次运行时终端会显示二维码，使用微信扫码并确认登录即可开始自动回复。

## 在 PyCharm 中运行

如果希望在 PyCharm 中部署和调试脚本，可按照以下步骤操作：

1. **导入项目**：
   - 打开 PyCharm，选择 *Open* 或 *Open Project*，指向本仓库所在的目录。
   - PyCharm 会自动识别 `requirements.txt` 并提示创建虚拟环境，可直接确认；若未提示，可在 *File → Settings → Project → Python Interpreter* 中手动创建或选择虚拟环境。

2. **安装依赖**：
   - 在 PyCharm 底部的 *Terminal* 中执行 `pip install -r requirements.txt`，或在 *Python Packages* 面板中搜索并安装依赖。

3. **配置运行参数（可选）**：
   - 进入 *Run → Edit Configurations...*，点击左上角的 `+` 号选择 *Python*。
   - 将 *Script path* 设置为 `wechat_auto_reply.py`，在 *Parameters* 中填写需要的命令行参数，例如：
     ```
     --default-reply "我暂时无法及时回复，有事请留言～" --friend-replies friend_replies.json --hot-reload
     ```
   - 如果需要从图形界面选择配置文件，可使用 PyCharm 的 *Environment variables* 或 *Working directory* 选项指定路径。

4. **运行并扫码登录**：
   - 点击运行按钮（或使用 `Shift+F10`），PyCharm 的运行窗口会显示二维码。
   - 使用微信扫码确认后，即可在 PyCharm 中实时查看日志输出。

## 扩展建议

- 结合自然语言处理（如 OpenAI API）生成更智能的回复。
- 增加对群聊消息或图片、语音的处理逻辑。
- 通过计划任务或容器化部署，实现 24/7 在线。

## 风险提示

该脚本基于微信网页版接口，可能受到官方策略调整的影响。请遵循微信用户协议，避免用于违法或骚扰行为。

## 开源协议

MIT License


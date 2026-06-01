# 合规购票辅助器

原始压缩包里的 `Automatic_ticket_purchase.py` 是 2022 年左右的大麦接口脚本，原 README 也写明“已停止维护”，且包含自动下单、接口签名、反自动化规避相关逻辑。当前准备发布到 GitHub 的版本只保留合规辅助器；`ticket_assistant.py` 不会自动提交订单、不会绕过验证码/排队/风控，也不会保存账号密码。

它能做的事情：

- 按你配置的开售时间倒计时。
- 开售前自动打开官方详情页。
- 到点响铃提醒。
- 可选地低频检查公开页面里是否出现“立即购买/选座购买”等关键词。

## 使用

在当前目录运行：

```shell
python ticket_assistant.py --init
```

然后编辑生成的 `ticket_config.json`：

- `item_id`：大麦详情页 URL 里的 `id`。
- `detail_url`：如果不是大麦，或你已经有完整详情页 URL，就填这里。
- `sale_start`：开售时间，例如 `2026-05-15 20:00:00`，按本机时区理解。
- `open_minutes_before`：开售前几分钟打开页面。

启动倒计时：

```shell
python ticket_assistant.py --watch
```

Windows 下也可以直接双击 `run_ticket_assistant.bat`。

立即打开页面：

```shell
python ticket_assistant.py --open
```

检查一次公开页面关键词：

```shell
python ticket_assistant.py --check
```

检查功能默认关闭。若开启，请把 `check_availability` 改为 `true`，脚本会强制至少 30 秒一次，避免高频刷新影响平台。

## 开售前清单

- 提前在官方页面登录。
- 确认实名认证、观演人、地址、支付方式都已准备好。
- 开售前保持浏览器页面可用。
- 到提醒后由你本人在官方页面选择票档/座位并确认订单。

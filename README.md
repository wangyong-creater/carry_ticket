# 合规购票辅助器

这是一个购票提醒和页面打开辅助脚本。它不会自动提交订单、不会绕过验证码/排队/风控，也不会保存账号密码；最终选票、选座、确认订单和付款都需要你本人在官方页面手动完成。

## 功能

- 按配置的开售时间倒计时。
- 开售前自动打开官方详情页。
- 到点响铃提醒。
- 可选地低频检查公开页面关键词，例如“立即购买”“选座购买”。

## 快速开始

创建配置文件：

```shell
python ticket_assistant.py --init
```

编辑生成的 `ticket_config.json`，填写：

- `item_id`：大麦详情页 URL 中 `id=` 后面的数字。
- `detail_url`：完整详情页 URL；如果填了它，可以不填 `item_id`。
- `sale_start`：开售时间，例如 `2026-05-15 20:00:00`。
- `open_minutes_before`：开售前几分钟打开页面。

启动倒计时：

```shell
python ticket_assistant.py --watch
```

Windows 下也可以直接双击：

```text
run_ticket_assistant.bat
```

## 常用命令

立即打开配置中的详情页：

```shell
python ticket_assistant.py --open
```

检查一次公开页面关键词：

```shell
python ticket_assistant.py --check
```

只演练流程，不打开浏览器：

```shell
python ticket_assistant.py --watch --dry-run
```

## 开售前清单

- 提前在官方页面登录账号。
- 确认实名认证、观演人、地址、支付方式已经准备好。
- 保持浏览器页面可用，电脑网络稳定。
- 提醒响起后，在官方页面手动选择票档/座位并确认订单。

## 说明

`ticket_config.json` 会被 Git 忽略，避免把你的本地配置或真实票页信息上传到仓库。仓库里只保留 `ticket_config.example.json` 作为示例。

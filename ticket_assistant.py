# -*- coding: utf-8 -*-
"""
Ticket purchase assistant.

This helper intentionally does not submit orders, bypass queues, solve
captchas, or call private purchase APIs. It opens the official ticket page,
keeps a countdown, and can do low-frequency keyword checks on the public page.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import webbrowser
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = BASE_DIR / "ticket_config.json"
EXAMPLE_CONFIG_PATH = BASE_DIR / "ticket_config.example.json"
MIN_CHECK_INTERVAL_SECONDS = 30
MAX_PAGE_BYTES = 2_000_000


@dataclass
class TicketConfig:
    platform: str
    item_id: str
    detail_url: str
    sale_start: str
    open_minutes_before: float
    check_availability: bool
    check_interval_seconds: int
    keywords: list[str]
    stop_when_keyword_found: bool
    notes: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TicketConfig":
        keywords = data.get("keywords") or ["立即购买", "选座购买", "开抢", "购买"]
        if not isinstance(keywords, list):
            raise ValueError("配置项 keywords 必须是字符串数组。")

        return cls(
            platform=str(data.get("platform") or "damai"),
            item_id=str(data.get("item_id") or "").strip(),
            detail_url=str(data.get("detail_url") or "").strip(),
            sale_start=str(data.get("sale_start") or "").strip(),
            open_minutes_before=float(data.get("open_minutes_before", 5)),
            check_availability=bool(data.get("check_availability", False)),
            check_interval_seconds=int(data.get("check_interval_seconds", 60)),
            keywords=[str(keyword) for keyword in keywords if str(keyword).strip()],
            stop_when_keyword_found=bool(data.get("stop_when_keyword_found", True)),
            notes=str(data.get("notes") or ""),
        )


def load_config(path: Path) -> TicketConfig:
    if not path.exists():
        raise FileNotFoundError(
            f"未找到配置文件: {path}\n"
            f"先运行: python ticket_assistant.py --init"
        )

    with path.open("r", encoding="utf-8") as config_file:
        data = json.load(config_file)
    return TicketConfig.from_dict(data)


def init_config(path: Path, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        print(f"配置文件已存在: {path}")
        print("如需重建示例配置，可加 --overwrite。")
        return

    if EXAMPLE_CONFIG_PATH.exists():
        config_text = EXAMPLE_CONFIG_PATH.read_text(encoding="utf-8")
    else:
        config_text = json.dumps(default_config(), ensure_ascii=False, indent=2)

    path.write_text(config_text, encoding="utf-8")
    print(f"已创建配置文件: {path}")
    print("请填写 item_id/detail_url 和 sale_start 后再运行 --watch。")


def default_config() -> dict[str, Any]:
    return {
        "platform": "damai",
        "item_id": "",
        "detail_url": "",
        "sale_start": "2026-05-15 20:00:00",
        "open_minutes_before": 5,
        "check_availability": False,
        "check_interval_seconds": 60,
        "keywords": ["立即购买", "选座购买", "开抢", "购买"],
        "stop_when_keyword_found": True,
        "notes": "先在官方页面登录账号、完成实名认证/观演人/地址信息。脚本只提醒和打开页面，不自动下单。",
    }


def apply_overrides(config: TicketConfig, args: argparse.Namespace) -> TicketConfig:
    if args.item_id:
        config.item_id = args.item_id.strip()
    if args.url:
        config.detail_url = args.url.strip()
    if args.sale_start:
        config.sale_start = args.sale_start.strip()
    if args.check:
        config.check_availability = True
    return config


def build_detail_url(config: TicketConfig) -> str:
    if config.detail_url:
        return config.detail_url

    if config.platform.lower() == "damai" and config.item_id:
        return f"https://detail.damai.cn/item.htm?id={config.item_id}"

    raise ValueError("请在配置里填写 detail_url，或填写大麦 item_id。")


def parse_sale_start(value: str) -> datetime | None:
    if not value:
        return None

    normalized = value.strip().replace("T", " ")
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d %H:%M",
    ]

    for date_format in formats:
        try:
            parsed = datetime.strptime(normalized, date_format)
            return parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
        except ValueError:
            pass

    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            "sale_start 格式不正确，请使用例如 2026-05-15 20:00:00。"
        ) from exc

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return parsed


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}小时{minutes:02d}分{secs:02d}秒"
    if minutes:
        return f"{minutes}分{secs:02d}秒"
    return f"{secs}秒"


def notify(message: str, repeat: int = 2) -> None:
    print()
    print("=" * 68)
    print(message)
    print("=" * 68)
    for _ in range(max(1, repeat)):
        try:
            if os.name == "nt":
                import winsound

                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                winsound.Beep(880, 250)
            else:
                print("\a", end="", flush=True)
        except Exception:
            print("\a", end="", flush=True)
        time.sleep(0.2)


def open_detail_page(url: str, dry_run: bool, reason: str) -> None:
    print(f"[打开页面] {reason}: {url}")
    if dry_run:
        print("[dry-run] 已跳过浏览器打开动作。")
        return
    webbrowser.open(url, new=2, autoraise=True)


def check_page_keywords(url: str, keywords: list[str]) -> list[str]:
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding": "identity",
        },
    )

    with urlopen(request, timeout=10) as response:
        raw = response.read(MAX_PAGE_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
        page_text = raw.decode(charset, errors="ignore")

    return [keyword for keyword in keywords if keyword in page_text]


def run_one_check(config: TicketConfig, url: str) -> bool:
    print(f"[检查页面] {datetime.now().strftime('%H:%M:%S')} {url}")
    try:
        found = check_page_keywords(url, config.keywords)
    except HTTPError as exc:
        print(f"[检查失败] HTTP {exc.code}: {exc.reason}")
        return False
    except URLError as exc:
        print(f"[检查失败] 网络不可达或被平台拦截: {exc.reason}")
        return False
    except Exception as exc:
        print(f"[检查失败] {exc}")
        return False

    if found:
        print(f"[发现关键词] {', '.join(found)}")
        return True

    print("[未发现关键词] 页面可能仍未开售，或内容由前端动态渲染。")
    return False


def sleep_until_next_tick(seconds: float) -> None:
    time.sleep(max(1.0, min(seconds, 15.0)))


def watch(config: TicketConfig, url: str, dry_run: bool) -> None:
    sale_start = parse_sale_start(config.sale_start)
    if sale_start is None:
        open_detail_page(url, dry_run, "未配置开售时间，立即打开")
        return

    check_interval = max(config.check_interval_seconds, MIN_CHECK_INTERVAL_SECONDS)
    open_before = max(0.0, config.open_minutes_before) * 60
    opened_before_sale = False
    opened_at_sale = False
    last_check_at = 0.0

    print(f"目标页面: {url}")
    print(f"开售时间: {sale_start.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"提前打开: {config.open_minutes_before:g} 分钟")
    if config.check_availability:
        print(f"页面检查: 每 {check_interval} 秒低频检查一次公开页面关键词")
    else:
        print("页面检查: 未开启，只做倒计时和打开页面")

    while True:
        now = datetime.now(sale_start.tzinfo)
        seconds_left = (sale_start - now).total_seconds()

        if seconds_left <= open_before and not opened_before_sale:
            open_detail_page(url, dry_run, "进入开售前准备时间")
            notify("页面已打开。请确认账号已登录、观演人/地址/支付方式已准备好。")
            opened_before_sale = True

        if config.check_availability:
            due_for_check = time.monotonic() - last_check_at >= check_interval
            if due_for_check:
                last_check_at = time.monotonic()
                if run_one_check(config, url):
                    open_detail_page(url, dry_run, "页面出现目标关键词")
                    notify("页面出现可购买相关关键词，请在官方页面手动完成后续步骤。", repeat=3)
                    if config.stop_when_keyword_found:
                        return

        if seconds_left <= 0 and not opened_at_sale:
            open_detail_page(url, dry_run, "到达开售时间")
            notify("开售时间到了，请在官方页面手动选择票档/座位并确认订单。", repeat=4)
            opened_at_sale = True
            if not config.check_availability:
                return

        if seconds_left > 0:
            print(f"[倒计时] 距离开售还有 {format_duration(seconds_left)}", end="\r", flush=True)
            next_tick = 1 if seconds_left <= 60 else 10
            sleep_until_next_tick(next_tick)
        else:
            print(f"[开售后] 继续低频检查中，按 Ctrl+C 退出。", end="\r", flush=True)
            sleep_until_next_tick(check_interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="合规购票辅助器：倒计时、提醒、打开官方页面，不自动下单。"
    )
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="配置文件路径")
    parser.add_argument("--init", action="store_true", help="创建 ticket_config.json 示例配置")
    parser.add_argument("--overwrite", action="store_true", help="配合 --init 覆盖已有配置")
    parser.add_argument("--watch", action="store_true", help="按配置倒计时并提醒")
    parser.add_argument("--open", action="store_true", help="立即打开官方详情页")
    parser.add_argument("--check", action="store_true", help="立即检查一次公开页面关键词")
    parser.add_argument("--dry-run", action="store_true", help="只打印动作，不打开浏览器")
    parser.add_argument("--item-id", default="", help="临时覆盖配置中的大麦 item_id")
    parser.add_argument("--url", default="", help="临时覆盖配置中的详情页 URL")
    parser.add_argument("--sale-start", default="", help="临时覆盖开售时间，例如 2026-05-15 20:00:00")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config_path = Path(args.config).expanduser().resolve()

    if args.init:
        init_config(config_path, args.overwrite)
        return 0

    try:
        config = apply_overrides(load_config(config_path), args)
        url = build_detail_url(config)
    except Exception as exc:
        print(exc, file=sys.stderr)
        return 2

    if args.open:
        open_detail_page(url, args.dry_run, "手动触发")

    if args.check:
        found = run_one_check(config, url)
        if found and not args.open:
            open_detail_page(url, args.dry_run, "检查到目标关键词")

    if args.watch or not (args.open or args.check):
        try:
            watch(config, url, args.dry_run)
        except KeyboardInterrupt:
            print("\n已退出。")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

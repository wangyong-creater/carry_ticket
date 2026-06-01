# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "购票辅助脚本_第一次使用说明.pdf"
FONT_PATH = Path(r"C:\Windows\Fonts\simhei.ttf")


def register_fonts() -> tuple[str, str]:
    if FONT_PATH.exists():
        pdfmetrics.registerFont(TTFont("SimHei", str(FONT_PATH)))
        return "SimHei", "SimHei"
    return "Helvetica", "Helvetica-Bold"


BODY_FONT, BOLD_FONT = register_fonts()


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def bullets(items: list[str], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item, style), leftIndent=0) for item in items],
        bulletType="bullet",
        leftIndent=16,
        bulletFontName=BODY_FONT,
        bulletFontSize=10,
        bulletIndent=4,
    )


def numbered(items: list[str], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item, style), leftIndent=0) for item in items],
        bulletType="1",
        leftIndent=18,
        bulletFontName=BODY_FONT,
        bulletFontSize=10,
        bulletIndent=4,
    )


def section(title: str, body: list) -> KeepTogether:
    return KeepTogether([p(title, styles["SectionTitle"]), Spacer(1, 0.12 * cm), *body])


def code_block(text: str) -> Table:
    rows = [[p(line.replace(" ", "&nbsp;"), styles["Code"])] for line in text.splitlines()]
    table = Table(rows, colWidths=[17.2 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F6F8")),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#D9DEE7")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def key_value_table(rows: list[tuple[str, str]]) -> Table:
    table = Table(
        [[p(left, styles["TableHead"]), p(right, styles["TableBody"])] for left, right in rows],
        colWidths=[4.2 * cm, 12.7 * cm],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF3F8")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CCD5E0")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D8DFE8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(BODY_FONT, 8)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawString(2 * cm, 1.2 * cm, "购票辅助脚本第一次使用说明")
    canvas.drawRightString(19 * cm, 1.2 * cm, f"第 {doc.page} 页")
    canvas.restoreState()


base_styles = getSampleStyleSheet()
styles = {
    "Title": ParagraphStyle(
        "Title",
        parent=base_styles["Title"],
        fontName=BOLD_FONT,
        fontSize=24,
        leading=32,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#16202A"),
        spaceAfter=12,
    ),
    "Subtitle": ParagraphStyle(
        "Subtitle",
        parent=base_styles["BodyText"],
        fontName=BODY_FONT,
        fontSize=11,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#536171"),
        spaceAfter=18,
    ),
    "SectionTitle": ParagraphStyle(
        "SectionTitle",
        parent=base_styles["Heading2"],
        fontName=BOLD_FONT,
        fontSize=15,
        leading=22,
        textColor=colors.HexColor("#1F3A5A"),
        spaceBefore=10,
        spaceAfter=4,
    ),
    "Body": ParagraphStyle(
        "Body",
        parent=base_styles["BodyText"],
        fontName=BODY_FONT,
        fontSize=10.5,
        leading=17,
        textColor=colors.HexColor("#243140"),
        alignment=TA_LEFT,
        spaceAfter=7,
    ),
    "Small": ParagraphStyle(
        "Small",
        parent=base_styles["BodyText"],
        fontName=BODY_FONT,
        fontSize=9.2,
        leading=14,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=6,
    ),
    "TableHead": ParagraphStyle(
        "TableHead",
        parent=base_styles["BodyText"],
        fontName=BOLD_FONT,
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1F3A5A"),
    ),
    "TableBody": ParagraphStyle(
        "TableBody",
        parent=base_styles["BodyText"],
        fontName=BODY_FONT,
        fontSize=9.3,
        leading=14,
        textColor=colors.HexColor("#263445"),
    ),
    "Code": ParagraphStyle(
        "Code",
        parent=base_styles["Code"],
        fontName=BODY_FONT,
        fontSize=8.8,
        leading=13,
        textColor=colors.HexColor("#172033"),
    ),
    "Warning": ParagraphStyle(
        "Warning",
        parent=base_styles["BodyText"],
        fontName=BODY_FONT,
        fontSize=10.2,
        leading=16,
        textColor=colors.HexColor("#7A3414"),
        backColor=colors.HexColor("#FFF4E6"),
        borderColor=colors.HexColor("#F6C177"),
        borderWidth=0.7,
        borderPadding=8,
        spaceAfter=10,
    ),
}


story = [
    p("购票辅助脚本第一次使用说明", styles["Title"]),
    p("适用于本文件夹里的 ticket_assistant.py。给第一次使用的朋友按步骤操作即可。", styles["Subtitle"]),
    p(
        "重要说明：这个辅助脚本只负责倒计时、提前打开官方详情页、到点提醒，以及可选的低频页面关键词检查。"
        "它不会自动提交订单、不会绕过验证码/排队/风控，也不会保存账号密码。最终选票、选座、确认订单和付款都需要本人在官方页面手动完成。",
        styles["Warning"],
    ),
    section(
        "一、先确认用哪个脚本",
        [
            bullets(
                [
                    "推荐使用：ticket_assistant.py，这是合规提醒版，适合给新手使用。",
                    "不建议运行：Automatic_ticket_purchase.py，这是旧版自动下单脚本，项目 README 也说明已停止维护，且可能不符合平台规则或已经失效。",
                    "Windows 用户可以直接双击 run_ticket_assistant.bat，它实际执行的是 python ticket_assistant.py --watch。",
                ],
                styles["Body"],
            )
        ],
    ),
    section(
        "二、第一次使用前准备",
        [
            numbered(
                [
                    "安装 Python，并确保命令行里输入 python 可以正常运行。",
                    "进入脚本文件夹：Automatic_ticket_purchase-master。",
                    "安装依赖：pip install -r requirements.txt。",
                    "提前打开官方购票网站，登录账号，完成实名认证、观演人、地址、支付方式等准备。",
                    "确认电脑时间准确，开售时间按本机时区理解。",
                ],
                styles["Body"],
            ),
            code_block("cd Automatic_ticket_purchase-master\npip install -r requirements.txt"),
        ],
    ),
    section(
        "三、生成或检查配置文件",
        [
            p("第一次使用时，先在脚本文件夹里运行初始化命令，生成 ticket_config.json。", styles["Body"]),
            code_block("python ticket_assistant.py --init"),
            p("如果 ticket_config.json 已存在，就直接打开它检查内容；不要把账号密码写进配置文件。", styles["Body"]),
        ],
    ),
    section(
        "四、填写 ticket_config.json",
        [
            key_value_table(
                [
                    ("platform", "默认 damai 即可。"),
                    ("item_id", "大麦详情页 URL 里的 id，例如 https://detail.damai.cn/item.htm?id=123456789 里的 123456789。"),
                    ("detail_url", "完整详情页地址。如果填了 detail_url，可以不填 item_id。非大麦平台也优先填完整 URL。"),
                    ("sale_start", "开售时间，例如 2026-05-15 20:00:00。格式建议固定为 年-月-日 时:分:秒。"),
                    ("open_minutes_before", "开售前几分钟自动打开页面，建议 3 到 10 分钟。"),
                    ("check_availability", "是否低频检查页面关键词。新手建议先保持 false，只用倒计时提醒。"),
                    ("check_interval_seconds", "开启检查后每隔多少秒检查一次。脚本会强制至少 30 秒一次，避免高频刷新。"),
                    ("keywords", "用于页面检查的关键词，例如“立即购买”“选座购买”“开抢”“购买”。"),
                ]
            ),
            Spacer(1, 0.2 * cm),
            p("示例配置：", styles["Body"]),
            code_block(
                '{\n'
                '  "platform": "damai",\n'
                '  "item_id": "123456789",\n'
                '  "detail_url": "",\n'
                '  "sale_start": "2026-05-15 20:00:00",\n'
                '  "open_minutes_before": 5,\n'
                '  "check_availability": false,\n'
                '  "check_interval_seconds": 60,\n'
                '  "keywords": ["立即购买", "选座购买", "开抢", "购买"],\n'
                '  "stop_when_keyword_found": true\n'
                '}'
            ),
        ],
    ),
    PageBreak(),
    section(
        "五、启动倒计时",
        [
            p("配置完成后，用下面任意一种方式启动。", styles["Body"]),
            bullets(
                [
                    "方式 A：双击 run_ticket_assistant.bat，适合不熟悉命令行的朋友。",
                    "方式 B：在命令行运行 python ticket_assistant.py --watch。",
                ],
                styles["Body"],
            ),
            code_block("python ticket_assistant.py --watch"),
            p(
                "启动后，窗口会显示目标页面、开售时间、提前打开分钟数，并开始倒计时。"
                "到达提前打开时间时，脚本会自动打开详情页并响铃提醒；到达开售时间时会再次提醒。",
                styles["Body"],
            ),
        ],
    ),
    section(
        "六、常用临时命令",
        [
            key_value_table(
                [
                    ("立即打开页面", "python ticket_assistant.py --open"),
                    ("只检查一次关键词", "python ticket_assistant.py --check"),
                    ("只演练不打开浏览器", "python ticket_assistant.py --watch --dry-run"),
                    ("临时指定 URL", "python ticket_assistant.py --watch --url \"完整详情页地址\""),
                    ("临时指定开售时间", "python ticket_assistant.py --watch --sale-start \"2026-05-15 20:00:00\""),
                    ("退出脚本", "在命令行窗口按 Ctrl + C。"),
                ]
            )
        ],
    ),
    section(
        "七、开售前检查清单",
        [
            bullets(
                [
                    "官方页面已经登录，且能正常进入详情页。",
                    "实名认证、观演人、收货地址或电子票信息已经提前填好。",
                    "支付方式可用，手机验证码、支付密码、余额或银行卡状态正常。",
                    "电脑网络稳定，浏览器不要开太多无关标签页。",
                    "提前几分钟运行脚本，并观察它是否正确打开目标详情页。",
                    "提醒响起后，在官方页面手动选择票档/座位，确认订单并付款。",
                ],
                styles["Body"],
            )
        ],
    ),
    section(
        "八、常见问题",
        [
            key_value_table(
                [
                    ("提示找不到配置文件", "先运行 python ticket_assistant.py --init，或确认当前目录就是脚本文件夹。"),
                    ("页面没有自动打开", "检查 detail_url 或 item_id 是否正确；也可以先运行 python ticket_assistant.py --open 测试。"),
                    ("开售时间不对", "检查 sale_start 是否写成 2026-05-15 20:00:00 这种格式，并确认电脑系统时间准确。"),
                    ("关键词检查失败", "平台页面可能限制抓取或由前端动态渲染。该功能只是辅助，不影响倒计时和打开页面。"),
                    ("会不会自动抢到票", "不会。脚本只提醒和打开页面，真正购票动作必须本人在官方页面完成。"),
                    ("是否需要填写账号密码", "不需要，也不要写进配置文件。请直接在官方页面登录。"),
                ]
            )
        ],
    ),
    p(
        "建议：第一次使用可以先把 sale_start 改成几分钟后的时间，运行 --watch --dry-run 做一次演练。"
        "确认流程没问题后，再改回真实开售时间。",
        styles["Warning"],
    ),
]


doc = SimpleDocTemplate(
    str(OUTPUT_PATH),
    pagesize=A4,
    rightMargin=2 * cm,
    leftMargin=2 * cm,
    topMargin=1.8 * cm,
    bottomMargin=1.8 * cm,
    title="购票辅助脚本第一次使用说明",
    author="Codex",
)
doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
print(OUTPUT_PATH)

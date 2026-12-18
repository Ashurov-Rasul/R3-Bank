"""Generates the UML class diagram of the 12 patterns → static/uml.svg.

Run:  .venv\\Scripts\\python.exe docs\\make_uml.py
Layout: 3 rows (pipeline stages) × 4 packages (one per pattern). Inside each
package — UML classes with stereotypes, attributes and methods; generalisation
(hollow triangle), realisation (dashed + hollow triangle), association and
composition. Between packages — numbered «uses» dependencies of the pipeline.
"""

from __future__ import annotations

import os
from html import escape

CAT = {
    "c": ("#7c3aed", "#f5f3ff", "Порождающий"),
    "s": ("#2563eb", "#eff6ff", "Структурный"),
    "b": ("#b7791f", "#fdf6e3", "Поведенческий"),
}
FONT = "Segoe UI, Arial, sans-serif"
CW = 6.3  # approx char width at 11px
LH = 15  # line height

# Each package: name, category, list of boxes {id, name, st (stereotype), a (attrs), m (methods), x, y (local)}, rels
PACKAGES = [
    (
        "Singleton",
        "c",
        [
            dict(
                id="core",
                name="BankCore",
                st="singleton",
                a=[
                    "-_instance: BankCore",
                    "+config: BankConfig",
                    "+event_bus: EventBus",
                    "+invoker: CommandInvoker",
                    "+gateways: dict",
                ],
                m=["+__new__(): BankCore"],
                x=10,
                y=10,
            ),
            dict(
                id="cfg",
                name="BankConfig",
                st="dataclass",
                a=["+block_score = 70", "+review_score = 40", "+reversal_window_min = 10"],
                m=[],
                x=225,
                y=10,
            ),
        ],
        [("core", "cfg", "compose")],
    ),
    (
        "Facade",
        "s",
        [
            dict(
                id="fac",
                name="BankingFacade",
                st="facade",
                a=["-core: BankCore", "-chain: FraudDetectionChain"],
                m=[
                    "+transfer(sender, receiver, amount)",
                    "+interbank_transfer(...)",
                    "+deposit(user, amount)",
                    "+pay_bill(...)",
                    "+reverse(user, txn_id)",
                    "+card_details(user, pin)",
                ],
                x=10,
                y=10,
            ),
        ],
        [],
    ),
    (
        "Proxy",
        "s",
        [
            dict(
                id="wa",
                name="WalletAccess",
                st="interface",
                a=[],
                m=["+debit(amount)", "+credit(amount)", "+card_details(pin)"],
                x=95,
                y=10,
            ),
            dict(
                id="ws",
                name="WalletService",
                st="",
                a=["-owner: User"],
                m=["+debit(amount)"],
                x=10,
                y=150,
            ),
            dict(
                id="px",
                name="SecureWalletProxy",
                st="proxy",
                a=["-_real: WalletAccess", "-actor: User"],
                m=["+authorize_debit()", "+check_pin(pin)"],
                x=170,
                y=150,
            ),
        ],
        [("ws", "wa", "realize"), ("px", "wa", "realize"), ("px", "ws", "assoc")],
    ),
    (
        "Builder",
        "c",
        [
            dict(
                id="tb",
                name="TransactionBuilder",
                st="builder",
                a=["-_strategy: FeeStrategy"],
                m=[
                    "+to_user(r)",
                    "+to_external(bank, iban)",
                    "+amount(tiyn)",
                    "+fee_strategy(s)",
                    "+build(): TransferDraft",
                ],
                x=10,
                y=10,
            ),
            dict(
                id="td",
                name="TransferDraft",
                st="frozen",
                a=["+amount_tiyn", "+fee_tiyn", "+risk_score"],
                m=["+with_risk(score, flags)"],
                x=210,
                y=60,
            ),
        ],
        [("tb", "td", "create")],
    ),
    (
        "Strategy",
        "b",
        [
            dict(
                id="fs",
                name="FeeStrategy",
                st="interface",
                a=[],
                m=["+calculate(amount): int"],
                x=10,
                y=10,
            ),
            dict(id="f1", name="InternalTransferFee", st="", a=[], m=[], x=34, y=110),
            dict(
                id="f2", name="InterbankStandardFee", st="", a=["rate = 0.3 %"], m=[], x=34, y=165
            ),
            dict(id="f3", name="InterbankInstantFee", st="", a=["rate = 1 %"], m=[], x=34, y=235),
            dict(
                id="fc",
                name="FeeCalculator",
                st="context",
                a=["-_strategy: FeeStrategy"],
                m=["+set_strategy(s)", "+fee_for(amount)"],
                x=230,
                y=10,
            ),
        ],
        [
            ("f1", "fs", "realize"),
            ("f2", "fs", "realize"),
            ("f3", "fs", "realize"),
            ("fc", "fs", "assoc"),
        ],
    ),
    (
        "Chain of Responsibility",
        "b",
        [
            dict(
                id="fh",
                name="FraudHandler",
                st="abstract",
                a=["-_next: FraudHandler"],
                m=["+set_next(h): FraudHandler", "+handle(ctx, risk)", "#check(ctx, risk)"],
                x=10,
                y=10,
            ),
            dict(id="h1", name="DailyLimitHandler", st="", a=[], m=[], x=34, y=150),
            dict(id="h2", name="VelocityHandler", st="", a=[], m=[], x=34, y=200),
            dict(id="h3", name="…ещё 8 правил", st="", a=[], m=[], x=34, y=250),
            dict(
                id="fdc",
                name="FraudDetectionChain",
                st="",
                a=["-head: FraudHandler"],
                m=["+evaluate(ctx): RiskAssessment"],
                x=205,
                y=200,
            ),
        ],
        [
            ("h1", "fh", "inherit"),
            ("h2", "fh", "inherit"),
            ("h3", "fh", "inherit"),
            ("fh", "fh", "self"),
            ("fdc", "fh", "assoc"),
        ],
    ),
    (
        "State",
        "b",
        [
            dict(
                id="ts",
                name="TransactionState",
                st="abstract",
                a=[],
                m=["+verify(ctx)", "+complete(ctx)", "+block(ctx, reason)", "+reverse(ctx)"],
                x=10,
                y=10,
            ),
            dict(id="s1", name="Draft · Verified", st="", a=[], m=[], x=34, y=160),
            dict(id="s2", name="Completed", st="", a=[], m=[], x=34, y=210),
            dict(id="s3", name="Blocked · Reversed", st="", a=[], m=[], x=34, y=260),
            dict(
                id="tl",
                name="TransactionLifecycle",
                st="context",
                a=["-_state: TransactionState"],
                m=["+transition_to(s)", "+verify() / complete()", "+reverse()"],
                x=205,
                y=10,
            ),
        ],
        [
            ("s1", "ts", "inherit"),
            ("s2", "ts", "inherit"),
            ("s3", "ts", "inherit"),
            ("tl", "ts", "assoc"),
        ],
    ),
    (
        "Command",
        "b",
        [
            dict(
                id="cm",
                name="Command",
                st="abstract",
                a=[],
                m=["+execute(): Transaction", "+undo()"],
                x=10,
                y=10,
            ),
            dict(id="c1", name="TransferCommand", st="", a=[], m=[], x=34, y=110),
            dict(id="c2", name="InterbankTransferCommand", st="", a=[], m=[], x=34, y=160),
            dict(id="c3", name="Deposit · BillPayment", st="", a=[], m=[], x=34, y=210),
            dict(
                id="ci",
                name="CommandInvoker",
                st="invoker",
                a=["-history: deque[50]"],
                m=["+execute(cmd)", "+undo(cmd)"],
                x=220,
                y=10,
            ),
        ],
        [
            ("c1", "cm", "inherit"),
            ("c2", "cm", "inherit"),
            ("c3", "cm", "inherit"),
            ("ci", "cm", "assoc"),
        ],
    ),
    (
        "Adapter",
        "s",
        [
            dict(
                id="pg",
                name="PaymentGateway",
                st="interface",
                a=[],
                m=["+send(iban, holder, tiyn, ref)", "+recall(ref): bool"],
                x=90,
                y=10,
            ),
            dict(id="a1", name="SteppeSwiftAdapter", st="adapter", a=[], m=[], x=10, y=130),
            dict(id="a2", name="AlatauApiAdapter", st="adapter", a=[], m=[], x=200, y=130),
            dict(
                id="l1",
                name="LegacySwiftClient",
                st="adaptee",
                a=[],
                m=["+transmit(xml): str"],
                x=10,
                y=215,
            ),
            dict(
                id="l2",
                name="AlatauOpenApi",
                st="adaptee",
                a=[],
                m=["+create_payment(dict)"],
                x=200,
                y=215,
            ),
        ],
        [
            ("a1", "pg", "realize"),
            ("a2", "pg", "realize"),
            ("a1", "l1", "assoc"),
            ("a2", "l2", "assoc"),
        ],
    ),
    (
        "Observer",
        "b",
        [
            dict(id="ob", name="Observer", st="interface", a=[], m=["+update(event)"], x=10, y=10),
            dict(
                id="eb",
                name="EventBus",
                st="subject",
                a=["-_subscribers: dict"],
                m=["+subscribe(event, o)", "+publish(event)"],
                x=225,
                y=10,
            ),
            dict(id="o1", name="NotificationObserver", st="", a=[], m=[], x=34, y=130),
            dict(id="o2", name="AuditLogObserver", st="", a=[], m=[], x=34, y=180),
            dict(id="o3", name="Cashback · FraudStats", st="", a=[], m=[], x=34, y=230),
        ],
        [
            ("eb", "ob", "aggregate"),
            ("o1", "ob", "realize"),
            ("o2", "ob", "realize"),
            ("o3", "ob", "realize"),
        ],
    ),
    (
        "Factory Method",
        "c",
        [
            dict(
                id="cc",
                name="ChannelCreator",
                st="abstract",
                a=[],
                m=["+create_channel(): Channel", "+deliver(user, msg, wrap)"],
                x=10,
                y=10,
            ),
            dict(
                id="cr",
                name="Sms/Email/Push/InAppCreator",
                st="",
                a=[],
                m=["+create_channel()"],
                x=10,
                y=150,
            ),
            dict(
                id="nc",
                name="NotificationChannel",
                st="abstract",
                a=[],
                m=["+send(user, msg)"],
                x=235,
                y=10,
            ),
            dict(id="np", name="Sms/Email/Push/InApp", st="product", a=[], m=[], x=235, y=150),
        ],
        [("cr", "cc", "inherit"), ("np", "nc", "inherit"), ("cr", "np", "create")],
    ),
    (
        "Decorator",
        "s",
        [
            dict(
                id="cd",
                name="ChannelDecorator",
                st="decorator",
                a=["-_wrapped: NotificationChannel"],
                m=["+send(user, msg)"],
                x=10,
                y=10,
            ),
            dict(id="d1", name="MaskSensitiveData", st="", a=[], m=[], x=34, y=140),
            dict(id="d2", name="SecurityAlert", st="", a=[], m=[], x=34, y=190),
            dict(id="d3", name="DeliveryLog", st="", a=[], m=[], x=34, y=240),
            dict(
                id="ncx",
                name="NotificationChannel",
                st="из Factory Method",
                a=[],
                m=[],
                x=260,
                y=10,
            ),
        ],
        [
            ("d1", "cd", "inherit"),
            ("d2", "cd", "inherit"),
            ("d3", "cd", "inherit"),
            ("cd", "ncx", "realize"),
            ("cd", "ncx", "aggregate2"),
        ],
    ),
]

FLOW = [  # numbered pipeline dependencies between packages
    ("Singleton", "Facade", "1 ядро"),
    ("Facade", "Proxy", "2 доступ"),
    ("Proxy", "Builder", "3 бланк"),
    ("Builder", "Strategy", "4 комиссия"),
    ("Strategy", "Chain of Responsibility", "5 сумма"),
    ("Chain of Responsibility", "State", "6 вердикт"),
    ("State", "Command", "7 VERIFIED"),
    ("Command", "Adapter", "8 чужой банк"),
    ("Adapter", "Observer", "9 событие"),
    ("Observer", "Factory Method", "10 канал"),
    ("Factory Method", "Decorator", "11 обёртка"),
]

CELL_W, CELL_H = 430, 340
PAD_X, PAD_Y, TOP = 30, 34, 96
GAP_X, GAP_Y = 74, 74


def box_size(b):
    lines = [b["name"]] + b["a"] + b["m"] + ([f"«{b['st']}»"] if b["st"] else [])
    w = max(len(s) for s in lines) * CW + 18
    h = LH + 8 + (LH if b["st"] else 0)
    if b["a"]:
        h += len(b["a"]) * LH + 6
    if b["m"]:
        h += len(b["m"]) * LH + 6
    if not b["a"] and not b["m"]:
        h += 4
    return max(w, 120), h


def render():
    out = []
    W = PAD_X * 2 + 4 * CELL_W + 3 * GAP_X
    H = TOP + 3 * CELL_H + 2 * GAP_Y + 60
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" font-size="11">'
    )
    out.append("""<defs>
<marker id="tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto"><path d="M1,1 L11,6 L1,11 Z" fill="#fff" stroke="#334155" stroke-width="1.2"/></marker>
<marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto"><path d="M1,1 L11,6 L1,11" fill="none" stroke="#334155" stroke-width="1.3"/></marker>
<marker id="dia" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="16" markerHeight="10" orient="auto"><path d="M1,5 L8,1 L15,5 L8,9 Z" fill="#334155"/></marker>
<marker id="diaw" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="16" markerHeight="10" orient="auto"><path d="M1,5 L8,1 L15,5 L8,9 Z" fill="#fff" stroke="#334155"/></marker>
<marker id="flow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto"><path d="M1,1 L11,6 L1,11 Z" fill="#059669"/></marker>
</defs>""")
    out.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(
        f'<text x="{PAD_X}" y="38" font-size="22" font-weight="700" fill="#0f172a">R³ Bank — диаграмма классов: 12 паттернов проектирования</text>'
    )
    out.append(
        f'<text x="{PAD_X}" y="62" font-size="13" fill="#475569">Тема №23 «Online Banking and Fraud Detection System». Зелёные стрелки — порядок, в котором паттерны передают друг другу перевод.</text>'
    )
    lx = W - 560
    for i, (k, (col, bg, title)) in enumerate(CAT.items()):
        out.append(
            f'<rect x="{lx + i * 150}" y="26" width="16" height="16" rx="3" fill="{bg}" stroke="{col}" stroke-width="2"/>'
            f'<text x="{lx + i * 150 + 22}" y="39" font-size="12.5" fill="#0f172a">{title}</text>'
        )
    out.append(
        f'<line x1="{lx + 450}" y1="34" x2="{lx + 490}" y2="34" stroke="#059669" stroke-width="2.4" marker-end="url(#flow)"/>'
        f'<text x="{lx + 496}" y="39" font-size="12.5" fill="#0f172a">поток</text>'
    )

    stage = [
        "Спикер 1 · ВХОД — кто и что отправляет",
        "Спикер 2 · РЕШЕНИЕ — сколько стоит и можно ли",
        "Спикер 3 · ИСПОЛНЕНИЕ И РЕАКЦИЯ — куда ушло и кто узнал",
    ]
    origin = {}
    for idx, (pname, cat, boxes, rels) in enumerate(PACKAGES):
        r, c = divmod(idx, 4)
        ox = PAD_X + c * (CELL_W + GAP_X)
        oy = TOP + r * (CELL_H + GAP_Y)
        origin[pname] = (ox, oy)
        col, bg, title = CAT[cat]
        if c == 0:
            out.append(
                f'<text x="{PAD_X}" y="{oy - 10}" font-size="13" font-weight="700" fill="#059669">{escape(stage[r])}</text>'
            )
        out.append(
            f'<rect x="{ox}" y="{oy}" width="{CELL_W}" height="{CELL_H}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.6"/>'
        )
        out.append(
            f'<path d="M{ox} {oy + 10} a10 10 0 0 1 10 -10 h{CELL_W - 20} a10 10 0 0 1 10 10 v20 h-{CELL_W} z" fill="{col}"/>'
        )
        out.append(
            f'<text x="{ox + 12}" y="{oy + 20}" font-size="13" font-weight="700" fill="#fff">{idx + 1}. {escape(pname)}</text>'
        )
        out.append(
            f'<text x="{ox + CELL_W - 12}" y="{oy + 20}" font-size="11" fill="#fff" text-anchor="end">{title}</text>'
        )
        geo = {}
        for b in boxes:
            w, h = box_size(b)
            x, y = ox + b["x"], oy + 38 + b["y"]
            w = min(w, CELL_W - b["x"] - 8)
            geo[b["id"]] = (x, y, w, h)
            out.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#334155" stroke-width="1.1"/>'
            )
            ty = y + 4
            if b["st"]:
                ty += LH - 3
                out.append(
                    f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" fill="#64748b" font-size="10">«{escape(b["st"])}»</text>'
                )
            ty += LH - 1
            italic = ' font-style="italic"' if b["st"] in ("abstract", "interface") else ""
            out.append(
                f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-weight="700" fill="#0f172a"{italic}>{escape(b["name"])}</text>'
            )
            ty += 6
            for section in (b["a"], b["m"]):
                if not section:
                    continue
                out.append(
                    f'<line x1="{x}" y1="{ty}" x2="{x + w}" y2="{ty}" stroke="#334155" stroke-width=".8"/>'
                )
                for line in section:
                    ty += LH
                    out.append(
                        f'<text x="{x + 7}" y="{ty - 2}" fill="#1e293b" font-family="Consolas, monospace" font-size="10.5">{escape(line)}</text>'
                    )
                ty += 6
        for a, b, kind in rels:
            ax, ay, aw, ah = geo[a]
            bx, by, bw, bh = geo[b]
            if kind == "self":
                out.append(
                    f'<path d="M{ax + aw} {ay + 22} h18 v24 h-18" fill="none" stroke="#334155" stroke-width="1.1" marker-end="url(#open)"/>'
                    f'<text x="{ax + aw + 21}" y="{ay + 38}" font-size="10" fill="#475569">next</text>'
                )
                continue
            # pick connection points
            if by + bh <= ay:  # b above a
                x1, y1, x2, y2 = ax + aw / 2, ay, bx + bw / 2, by + bh
            elif ay + ah <= by:  # b below a
                x1, y1, x2, y2 = ax + aw / 2, ay + ah, bx + bw / 2, by
            elif bx >= ax + aw:  # b right
                x1, y1, x2, y2 = ax + aw, ay + ah / 2, bx, by + bh / 2
            else:  # b left
                x1, y1, x2, y2 = ax, ay + ah / 2, bx + bw, by + bh / 2
            siblings = [r for r in rels if r[1] == b and r[2] in ("inherit", "realize")]
            if (
                kind in ("inherit", "realize")
                and by + bh <= ay
                and len(siblings) >= 2
                and all(geo[r[0]][0] == ax for r in siblings)
            ):
                # stacked subclasses: shared trunk on the left, into the parent's bottom
                trunk = ax - 12
                x1, y1, x2, y2 = ax, ay + ah / 2, trunk, by + bh
                d = f"M{x1} {y1} H{trunk} V{y2}"
            elif kind in ("inherit", "realize") and abs(x1 - x2) > 1 and y1 != ay + ah / 2:
                # orthogonal elbow for hierarchy
                mid = (y1 + y2) / 2
                d = f"M{x1} {y1} V{mid} H{x2} V{y2}"
            else:
                d = f"M{x1} {y1} L{x2} {y2}"
            dash = ' stroke-dasharray="5 4"' if kind in ("realize", "create") else ""
            if kind in ("inherit", "realize"):
                mk = 'marker-end="url(#tri)"'
            elif kind in ("compose",):
                mk = 'marker-start="url(#dia)"'
            elif kind in ("aggregate", "aggregate2"):
                mk = 'marker-start="url(#diaw)"'
            else:
                mk = 'marker-end="url(#open)"'
            out.append(
                f'<path d="{d}" fill="none" stroke="#334155" stroke-width="1.1"{dash} {mk}/>'
            )
            if kind == "create":
                out.append(
                    f'<text x="{(x1 + x2) / 2 + 4}" y="{(y1 + y2) / 2 - 4}" font-size="10" fill="#475569">«create»</text>'
                )

    # pipeline arrows
    for a, b, label in FLOW:
        ax, ay = origin[a]
        bx, by = origin[b]
        if ay == by:
            x1, y1, x2, y2 = ax + CELL_W, ay + CELL_H / 2, bx, by + CELL_H / 2
            d = f"M{x1} {y1} L{x2 - 2} {y2}"
            tx, ty = (x1 + x2) / 2, y1 - 8
        else:
            x1, y1 = ax + CELL_W / 2, ay + CELL_H
            x2, y2 = bx + CELL_W - 14, by
            mid = y1 + 20
            d = f"M{x1} {y1} V{mid} H{x2} V{y2 - 2}"
            tx, ty = (x1 + x2) / 2, mid - 6
        out.append(
            f'<path d="{d}" fill="none" stroke="#059669" stroke-width="2.4" marker-end="url(#flow)"/>'
        )
        out.append(
            f'<text x="{tx}" y="{ty}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#047857">{escape(label)}</text>'
        )
    out.append(
        f'<text x="{PAD_X}" y="{H - 22}" font-size="11.5" fill="#64748b">Обозначения UML: ─▷ наследование · - -▷ реализация интерфейса · ─> ассоциация · ◆─ композиция · ◇─ агрегация · - -> «create» — создаёт объект.</text>'
    )
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "..", "static", "uml.svg")
    with open(target, "w", encoding="utf-8") as f:
        f.write(render())
    print("written", os.path.normpath(target))

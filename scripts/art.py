"""Contact buttons. Run after changing them:  python scripts/art.py"""
import json

from common import BLOOD, FOG, RED, ROOT, chamfer, save, svg, text, text_width

ICONS = json.loads((ROOT / "assets/icons.json").read_text())


def button(name, label, icon):
    w, h = 52 + round(text_width(label, 17, "bold")) + 20, 44
    shape = chamfer(2, 2, w - 4, h - 4, 10)
    body = (f'<path d="{shape}" fill="url(#b)" stroke="{BLOOD}" stroke-width="1.5"/>'
            f'<path d="M12,42H{w - 12}" stroke="{RED}" stroke-width="2"><animate attributeName="opacity" dur="4s" repeatCount="indefinite" values=".35;1;.35"/></path>'
            f'<path transform="translate(16,12) scale(.8333)" d="{ICONS[icon]}" fill="{RED}"/>' + text(48, 28, label, 17, FOG, "bold"))
    save(f"btn-{name}.svg", svg(w, h, body, label, '<linearGradient id="b" x2="0" y2="1"><stop stop-color="#0c0c0f"/><stop offset="1" stop-color="#2a060c"/></linearGradient>'))


if __name__ == "__main__":
    button("facebook", "Facebook", "facebook")
    button("instagram", "Instagram", "instagram")
    button("email", "Email", "gmail")

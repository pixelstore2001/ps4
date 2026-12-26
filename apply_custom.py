import re
import time
from pathlib import Path

css_path = Path("custom.css")
custom_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

replacements = {
    "PS4 Exploit Host by GamerHack": "PIXEL STORE | PS4 HOST",
    "GoldHEN Host by GamerHack": "PIXEL STORE Host",
    "Host by GamerHack": "Host by PIXEL STORE",
    "by GamerHack": "by PIXEL STORE",
    "Select Your Firmware": "اختر إصدار جهازك - SELECT YOUR FIRMWARE",
}

style_block = f"\n<!-- PS_STYLE_START -->\n<style>\n{custom_css}\n</style>\n<!-- PS_STYLE_END -->\n"

brand_header = """<!-- PS_HEADER_START -->
<div class="ps-brand-header">
  <div class="ps-brand-title">PIXEL STORE</div>
  <div class="ps-brand-sub">PS4 EXPLOIT HOST &bull; GAMING &amp; MAINTENANCE</div>
</div>
<!-- PS_HEADER_END -->"""

center_logo_html = """<!-- PS_LOGO_START -->
<div class="ps-logo-wrap">
  <div class="ps-center-logo">PIXEL<span>STORE</span></div>
</div>
<!-- PS_LOGO_END -->"""

footer_html = """<!-- PS_FOOTER_START -->
<div class="ps-footer">
  <div class="ps-contact-row">
    <a class="ps-contact-badge" href="tel:07762900065">
      <span>PHONE:</span> 07762900065
    </a>
    <a class="ps-contact-badge" href="https://instagram.com/af.28g" target="_blank" rel="noopener">
      <span>INSTAGRAM:</span> @af.28g
    </a>
  </div>
</div>
<!-- PS_FOOTER_END -->"""

# كلمات العناصر المطلوب إخفاؤها من الـ HTML مباشرة (بدون JS)
hide_keywords = (
    "Special Thanks",
    "_AlAzif",
    "ChendoChap",
    "Kameleonre",
    "SiSTR0",
    "For Donations",
    "Designed by:",
    "@GamerHack93",
    "Donate with Bitcoin",
)

def hide_matching_blocks(html_text: str) -> str:
    # إخفاء أسطر المطورين والتبرعات فقط في وسوم النصوص دون المساس بـ <script>
    pattern = re.compile(
        r"(<(?:p|div|h[1-6]|footer|button|center|span)\b[^>]*>)(.*?)(</(?:p|div|h[1-6]|footer|button|center|span)>)",
        flags=re.IGNORECASE | re.DOTALL,
    )
    def repl(match):
        open_tag, inner, close_tag = match.group(1), match.group(2), match.group(3)
        if "ps-brand-header" in open_tag or "ps-footer" in open_tag:
            return match.group(0)
        if any(k in inner for k in hide_keywords) and len(inner) < 600:
            return f'<!-- hidden by pixel store -->'
        return match.group(0)
    return pattern.sub(repl, html_text)

html_count = 0
for html_path in Path(".").rglob("*"):
    if not html_path.is_file() or html_path.suffix.lower() not in (".html", ".htm"):
        continue
    if any(part.startswith(".") for part in html_path.parts):
        continue

    try:
        html = html_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue

    # إزالة أي حقن قديم
    for tag in ("PS_STYLE", "PS_HEADER", "PS_LOGO", "PS_FOOTER"):
        html = re.sub(rf"<!-- {tag}_START -->.*?<!-- {tag}_END -->", "", html, flags=re.DOTALL)

    for old_text, new_text in replacements.items():
        html = html.replace(old_text, new_text)

    # إخفاء أسماء المطورين والتبرعات بشكل ثابت (بدون تشغيل JS)
    html = hide_matching_blocks(html)

    # إخفاء صور شعار GoldHEN الثابتة إن وجدت
    html = re.sub(r"<img\b[^>]*>", "", html, flags=re.IGNORECASE)

    # إدراج الهيدر بعد <body>
    if re.search(r"<body[^>]*>", html, flags=re.IGNORECASE):
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + brand_header, html, count=1, flags=re.IGNORECASE)

    # إضافة شعار PIXEL STORE في صفحة g2all وصفحات الانتظار بدون JS
    is_g2all = "g2all" in str(html_path).lower()
    logo_part = center_logo_html if is_g2all else ""

    # حقن CSS والبطاقة السفلية قبل </body> بدون أي كود <script>
    end_injection = (style_block if custom_css else "") + logo_part + "\n" + footer_html
    if re.search(r"</body>", html, flags=re.IGNORECASE):
        html = re.sub(r"</body>", lambda _: end_injection + "\n</body>", html, count=1, flags=re.IGNORECASE)
    else:
        html += "\n" + end_injection

    html_path.write_text(html, encoding="utf-8")
    html_count += 1

# تحديث ملفات الكاش الأوفلاين لإجبار متصفح الـ PS4 على سحب النسخة النظيفة
stamp = f"# PixelStoreUpdate: {int(time.time())}"
manifest_count = 0
for m_path in Path(".").rglob("*"):
    if not m_path.is_file() or m_path.suffix.lower() not in (".manifest", ".appcache"):
        continue
    if any(part.startswith(".") for part in m_path.parts):
        continue
    try:
        m_text = m_path.read_text(encoding="utf-8", errors="ignore")
        m_text = re.sub(r"\n?# PixelStoreUpdate:.*", "", m_text)
        m_path.write_text(m_text.rstrip() + "\n" + stamp + "\n", encoding="utf-8")
        manifest_count += 1
    except Exception:
        continue

print(f"Updated {html_count} HTML files (0 JS injected) and {manifest_count} manifest files.")

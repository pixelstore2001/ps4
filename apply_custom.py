import re
from pathlib import Path

css_path = Path("custom.css")
custom_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

# استبدال النصوص في الصفحة الرئيسية والصفحات الفرعية (مثل g2all)
replacements = {
    "PS4 Exploit Host by GamerHack": "PIXEL STORE | PS4 HOST",
    "Host by GamerHack": "Host by PIXEL STORE",
    "by GamerHack": "by PIXEL STORE",
    "Select Your Firmware": "اختر إصدار جهازك - SELECT YOUR FIRMWARE",
}

brand_header = """
<div class="ps-brand-header">
  <div class="ps-brand-title">PIXEL STORE</div>
  <div class="ps-brand-sub">PS4 EXPLOIT HOST &bull; GAMING &amp; MAINTENANCE</div>
</div>
"""

footer_and_cleanup = """
<div class="ps-footer">
  <div class="ps-footer-title">PIXEL STORE</div>
  <div class="ps-contact-row">
    <a class="ps-contact-badge" href="tel:07762900065">
      <span>PHONE:</span> 07762900065
    </a>
    <a class="ps-contact-badge" href="https://instagram.com/af.28g" target="_blank" rel="noopener">
      <span>INSTAGRAM:</span> @af.28g
    </a>
  </div>
</div>

<script>
(function () {
  var selectors = document.querySelectorAll('button, a, div, p, span, h1, h2, h3');
  for (var i = 0; i < selectors.length; i++) {
    var el = selectors[i];
    if (el.closest && (el.closest('.ps-brand-header') || el.closest('.ps-footer'))) {
      continue;
    }
    var txt = (el.textContent || '').trim();
    if (
      txt.indexOf('For Donations') !== -1 ||
      txt.indexOf('Designed by:') !== -1 ||
      txt.indexOf('@GamerHack93') !== -1 ||
      txt.indexOf('Donate with Bitcoin') !== -1
    ) {
      if (el.children.length <= 2) {
        el.style.display = 'none';
      }
    }
  }
})();
</script>
"""

style_block = f"\n<style>\n{custom_css}\n</style>\n"

count = 0
for html_path in Path(".").rglob("*.html"):
    # تجاهل المجلدات المخفية مثل .git أو .github
    if any(part.startswith(".") for part in html_path.parts):
        continue

    try:
        html = html_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue

    # تجنب تكرار الحقن إذا كان مطبّقاً مسبقاً
    if "ps-brand-header" in html:
        continue

    # 1. استبدال النصوص
    for old_text, new_text in replacements.items():
        html = html.replace(old_text, new_text)

    # 2. حقن التصميم داخل <head>
    if custom_css:
        if re.search(r"</head>", html, flags=re.IGNORECASE):
            html = re.sub(
                r"</head>",
                lambda _: style_block + "</head>",
                html,
                count=1,
                flags=re.IGNORECASE,
            )
        else:
            html = style_block + html

    # 3. إدراج هيدر Pixel Store بعد وسم <body>
    if re.search(r"<body[^>]*>", html, flags=re.IGNORECASE):
        html = re.sub(
            r"(<body[^>]*>)",
            lambda m: m.group(1) + brand_header,
            html,
            count=1,
            flags=re.IGNORECASE,
        )

    # 4. إدراج بطاقة التواصل قبل </body>
    if re.search(r"</body>", html, flags=re.IGNORECASE):
        html = re.sub(
            r"</body>",
            lambda _: footer_and_cleanup + "\n</body>",
            html,
            count=1,
            flags=re.IGNORECASE,
        )
    else:
        html += footer_and_cleanup

    html_path.write_text(html, encoding="utf-8")
    count += 1

print(f"Pixel Store theme applied to {count} HTML files.")

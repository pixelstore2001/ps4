import re
from pathlib import Path

css_path = Path("custom.css")
custom_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

# استبدال النصوص الظاهرة فقط (بدون المساس بأسماء ملفات التعديل البرمجية)
replacements = {
    "PS4 Exploit Host by GamerHack": "PIXEL STORE | PS4 HOST",
    "GoldHEN Host by GamerHack": "PIXEL STORE Host",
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
  // 1. شعار PIXEL STORE مدمج يعمل أوفلاين لاستبدال صورة GOLD HEN
  var pixelLogoSvg = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 120" width="220" height="102">' +
    '<defs>' +
    '<linearGradient id="pg" x1="0%" y1="0%" x2="0%" y2="100%">' +
    '<stop offset="0%" stop-color="#00f0ff"/>' +
    '<stop offset="100%" stop-color="#7c3aed"/>' +
    '</linearGradient>' +
    '</defs>' +
    '<rect x="6" y="6" width="248" height="108" fill="#13172a" stroke="#00f0ff" stroke-width="5"/>' +
    '<rect x="13" y="13" width="234" height="94" fill="none" stroke="#7c3aed" stroke-width="2" stroke-dasharray="6,4"/>' +
    '<text x="130" y="55" text-anchor="middle" font-family="Courier New, monospace" font-weight="900" font-size="34" fill="url(#pg)" letter-spacing="4">PIXEL</text>' +
    '<text x="130" y="92" text-anchor="middle" font-family="Courier New, monospace" font-weight="900" font-size="34" fill="#ffffff" letter-spacing="4">STORE</text>' +
    '</svg>'
  );

  // استبدال صورة GOLD HEN في وسط الصفحة مع الحفاظ على أي أحداث نقر مرتبطة بها
  var imgs = document.querySelectorAll('img');
  for (var j = 0; j < imgs.length; j++) {
    var img = imgs[j];
    if (img.closest && (img.closest('.ps-brand-header') || img.closest('.ps-footer'))) {
      continue;
    }
    img.src = pixelLogoSvg;
    img.alt = 'PIXEL STORE';
    img.style.borderRadius = '0';
  }

  // 2. إخفاء أسماء المطورين والتبرعات واستبدال أي نص GOLD HEN ظاهر
  var selectors = document.querySelectorAll('button, a, div, p, span, h1, h2, h3, h4, footer');
  for (var i = 0; i < selectors.length; i++) {
    var el = selectors[i];
    if (el.closest && (el.closest('.ps-brand-header') || el.closest('.ps-footer'))) {
      continue;
    }
    var txt = (el.textContent || '').trim();
    if (!txt || txt.length > 260) {
      continue;
    }

    // إخفاء سطر الشكر وأسماء المطورين والتبرعات
    if (
      txt.indexOf('Special Thanks') !== -1 ||
      txt.indexOf('_AlAzif') !== -1 ||
      txt.indexOf('ChendoChap') !== -1 ||
      txt.indexOf('Kameleonre') !== -1 ||
      txt.indexOf('SiSTR0') !== -1 ||
      txt.indexOf('For Donations') !== -1 ||
      txt.indexOf('Designed by:') !== -1 ||
      txt.indexOf('@GamerHack93') !== -1 ||
      txt.indexOf('Donate with Bitcoin') !== -1
    ) {
      if (el.children.length <= 10) {
        el.style.display = 'none';
      }
      continue;
    }

    // إذا كان شعار GOLD HEN عبارة عن نص وليس صورة
    var upper = txt.toUpperCase().replace(/\s+/g, '');
    if (upper === 'GOLDHEN' && el.children.length <= 2) {
      el.textContent = 'PIXEL STORE';
    }
  }
})();
</script>
"""

style_block = f"\n<style>\n{custom_css}\n</style>\n"

count = 0
for html_path in Path(".").rglob("*.html"):
    if any(part.startswith(".") for part in html_path.parts):
        continue

    try:
        html = html_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue

    if "ps-brand-header" in html:
        continue

    for old_text, new_text in replacements.items():
        html = html.replace(old_text, new_text)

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

    if re.search(r"<body[^>]*>", html, flags=re.IGNORECASE):
        html = re.sub(
            r"(<body[^>]*>)",
            lambda m: m.group(1) + brand_header,
            html,
            count=1,
            flags=re.IGNORECASE,
        )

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

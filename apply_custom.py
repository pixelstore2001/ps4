from pathlib import Path

html_path = Path("index.html")
css_path = Path("custom.css")

html = html_path.read_text(encoding="utf-8")

# 1. استبدال النصوص الأساسية
replacements = {
    "PS4 Exploit Host by GamerHack": "PIXEL STORE | PS4 HOST",
    "Select Your Firmware": "اختر إصدار جهازك - SELECT YOUR FIRMWARE",
}

for old_text, new_text in replacements.items():
    html = html.replace(old_text, new_text)

# 2. حقن ملف التصميم custom.css داخل <head>
if css_path.exists():
    custom_css = css_path.read_text(encoding="utf-8")
    style_tag = f"\n<style>\n{custom_css}\n</style>\n</head>"
    if "</head>" in html:
        html = html.replace("</head>", style_tag, 1)

# 3. شريط شعار Pixel Store العلوي
brand_header = """
<div class="ps-brand-header">
  <div class="ps-brand-title">PIXEL STORE</div>
  <div class="ps-brand-sub">PS4 EXPLOIT HOST &bull; GAMING &amp; MAINTENANCE</div>
</div>
"""

# إدراج الهيدر مباشرة بعد وسم <body>
body_pos = html.lower().find("<body")
if body_pos != -1:
    body_close = html.find(">", body_pos)
    if body_close != -1:
        html = html[:body_close + 1] + brand_header + html[body_close + 1:]

# 4. بطاقة التواصل السفلية + سكربت خفيف (ES5 متوافق مع PS4) لإخفاء التبرعات والتوقيع الأصلي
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
      txt.indexOf('special thanks to all the devs') !== -1 ||
      txt.indexOf('Donate with Bitcoin') !== -1
    ) {
      if (el.children.length <= 2) {
        el.style.display = 'none';
      }
    }
  }
})();
</script>
</body>
"""

if "</body>" in html:
    html = html.replace("</body>", footer_and_cleanup, 1)
else:
    html += footer_and_cleanup

html_path.write_text(html, encoding="utf-8")
print("Pixel Store theme applied successfully.")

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

footer_and_cleanup = """<!-- PS_FOOTER_START -->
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
  function isCustom(el) {
    while (el && el.nodeType === 1) {
      var cls = (el.className && typeof el.className === 'string') ? el.className : '';
      if (
        cls.indexOf('ps-brand-header') !== -1 ||
        cls.indexOf('ps-footer') !== -1 ||
        cls.indexOf('ps-center-logo') !== -1
      ) {
        return true;
      }
      el = el.parentNode;
    }
    return false;
  }

  function createPixelLogo() {
    var box = document.createElement('div');
    box.className = 'ps-center-logo';
    box.innerHTML = 'PIXEL<span>STORE</span>';
    return box;
  }

  function applyFixes() {
    var logoReplaced = !!document.querySelector('.ps-center-logo');

    // 1. استبدال أي img أو svg أو canvas
    var media = document.querySelectorAll('img, svg, canvas');
    for (var m = 0; m < media.length; m++) {
      var item = media[m];
      if (isCustom(item) || item.getAttribute('data-ps-hidden')) {
        continue;
      }
      item.style.display = 'none';
      item.setAttribute('data-ps-hidden', '1');
      if (!logoReplaced && item.parentNode) {
        var logo = createPixelLogo();
        if (item.onclick) {
          logo.onclick = item.onclick;
        }
        item.parentNode.insertBefore(logo, item);
        logoReplaced = true;
      }
    }

    // 2. فحص جميع العناصر لإزالة أي خلفية صورة (url) بما فيها عناصر g2all
    var allEls = document.querySelectorAll('body *');
    for (var k = 0; k < allEls.length; k++) {
      var el = allEls[k];
      var tag = el.tagName ? el.tagName.toLowerCase() : '';
      if (tag === 'script' || tag === 'style' || isCustom(el) || el.getAttribute('data-ps-logo-done')) {
        continue;
      }
      var cs = window.getComputedStyle ? window.getComputedStyle(el, null) : null;
      var csB = window.getComputedStyle ? window.getComputedStyle(el, '::before') : null;
      var csA = window.getComputedStyle ? window.getComputedStyle(el, '::after') : null;

      var bg = cs ? (cs.backgroundImage || '') : '';
      var bgB = csB ? (csB.backgroundImage || '') : '';
      var bgA = csA ? (csA.backgroundImage || '') : '';

      if (bg.indexOf('url(') !== -1 || bgB.indexOf('url(') !== -1 || bgA.indexOf('url(') !== -1) {
        el.className = (el.className ? el.className + ' ' : '') + 'ps-replaced-logo';
        el.style.backgroundImage = 'none';
        el.setAttribute('data-ps-logo-done', '1');
        if (!logoReplaced) {
          el.innerHTML = '';
          el.appendChild(createPixelLogo());
          logoReplaced = true;
        }
      }
    }

    // 3. في صفحة g2all إذا كان شعار GoldHEN ضمن خلفية body، نضيف شعار PIXEL STORE في المنتصف
    if (!logoReplaced && window.location.href.toLowerCase().indexOf('g2all') !== -1) {
      var wrap = document.createElement('div');
      wrap.style.margin = '75px auto 30px auto';
      wrap.style.textAlign = 'center';
      wrap.appendChild(createPixelLogo());
      var footer = document.querySelector('.ps-footer');
      if (footer && footer.parentNode) {
        footer.parentNode.insertBefore(wrap, footer);
      } else {
        document.body.appendChild(wrap);
      }
      logoReplaced = true;
    }

    // 4. إخفاء أسماء المطورين والتبرعات
    var textEls = document.querySelectorAll('button, a, div, p, span, h1, h2, h3, h4, footer');
    for (var i = 0; i < textEls.length; i++) {
      var tel = textEls[i];
      if (isCustom(tel)) {
        continue;
      }
      var txt = (tel.textContent || '').replace(/^\s+|\s+$/g, '');
      if (!txt || txt.length > 260) {
        continue;
      }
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
        if (tel.children.length <= 10) {
          tel.style.display = 'none';
        }
      }
    }
  }

  applyFixes();
  if (window.addEventListener) {
    window.addEventListener('load', applyFixes, false);
  }
  setTimeout(applyFixes, 400);
})();
</script>
<!-- PS_FOOTER_END -->"""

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

    # إزالة أي حقن قديم قبل إعادة التطبيق
    html = re.sub(r"<!-- PS_STYLE_START -->.*?<!-- PS_STYLE_END -->", "", html, flags=re.DOTALL)
    html = re.sub(r"<!-- PS_HEADER_START -->.*?<!-- PS_HEADER_END -->", "", html, flags=re.DOTALL)
    html = re.sub(r"<!-- PS_FOOTER_START -->.*?<!-- PS_FOOTER_END -->", "", html, flags=re.DOTALL)

    for old_text, new_text in replacements.items():
        html = html.replace(old_text, new_text)

    if re.search(r"<body[^>]*>", html, flags=re.IGNORECASE):
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + brand_header, html, count=1, flags=re.IGNORECASE)

    # حقن التصميم والبطاقة في نهاية الصفحة قبل </body> لضمان تغلبها على أي تنسيق داخلي في g2all
    end_injection = (style_block if custom_css else "") + footer_and_cleanup
    if re.search(r"</body>", html, flags=re.IGNORECASE):
        html = re.sub(r"</body>", lambda _: end_injection + "\n</body>", html, count=1, flags=re.IGNORECASE)
    else:
        html += "\n" + end_injection

    html_path.write_text(html, encoding="utf-8")
    html_count += 1

# تحديث ملفات الكاش الأوفلاين لإجبار الـ PS4 على سحب النسخة الجديدة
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

print(f"Updated {html_count} HTML files and {manifest_count} manifest files.")

#!/usr/bin/env python3
"""Gera o index.html a partir de template.html + um ficheiro de configuração.

Uso:  python3 build.py                 -> usa config.json, escreve index.html
      python3 build.py outro.json out.html

Textos traduzíveis no config têm a forma {"pt": "...", "en": "..."}.
"""
import json, re, sys

cfg_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
out_path = sys.argv[2] if len(sys.argv) > 2 else "index.html"
c = json.load(open(cfg_path, encoding="utf-8"))
html = open("template.html", encoding="utf-8").read()
tk = c["ticker"]
contract = c["contract"]

# ---------- Textos comuns a todos os sites (PT / EN) ----------
UI = {
  "nav_about": ("Sobre", "About"),
  "nav_how": ("Como Comprar", "How to Buy"),
  "nav_chart": ("Gráfico", "Chart"),
  "buy": ("COMPRAR {t}", "BUY {t}"),
  "miniapp": ("🌍 ABRIR MINI-APP", "🌍 OPEN MINI-APP"),
  "book": ("📖 O LIVRO DA QUINTA", "📖 THE FARM BOOK"),
  "contract": ("Contrato", "Contract"),
  "copy": ("Copiar", "Copy"),
  "copied": ("Copiado!", "Copied!"),
  "card_label": ("Contrato do token ({t} · World Chain)", "Token contract ({t} · World Chain)"),
  "warn": ("⚠️ Confirma sempre o contrato antes de comprar. Copia-o só daqui ou dos links oficiais.", "⚠️ Always check the contract before buying. Copy it only from here or from the official links."),
  "l_chart": ("Gráfico", "Chart"),
  "l_explorer": ("Explorador", "Explorer"),
  "l_holders": ("Holders", "Holders"),
  "l_token": ("Token", "Token"),
  "l_pool": ("Pool", "Pool"),
  "s1_t": ("Prepara a Carteira", "Set Up Your Wallet"),
  "s1_p": ("Instala a MetaMask ou Rabby.", "Install MetaMask or Rabby."),
  "s2_t": ("Adiciona a Rede", "Add the Network"),
  "s2_p": ("Muda para a rede World Chain.", "Switch to the World Chain network."),
  "s3_t": ("Carrega o Ouro", "Load Up on Gold"),
  "s3_p": ("Adquire ETH na World Chain.", "Get ETH on World Chain."),
  "s4_t": ("Faz a Troca", "Make the Swap"),
  "s4_p": ("Usa o link da Uniswap e troca por {t}.", "Use the Uniswap link and swap for {t}."),
  "lore_title": ("A Lenda", "The Legend"),
  "disclaimer": (
    "<strong>Aviso:</strong> Este token é apenas para fins de entretenimento. Não é aconselhamento financeiro. Faz a tua própria pesquisa (DYOR).",
    "<strong>Disclaimer:</strong> This token is for entertainment purposes only. It is not financial advice. Do your own research (DYOR)."),
}
tr = {"pt": {}, "en": {}}
for k, (pt, en) in UI.items():
    tr["pt"][k] = pt.replace("{t}", tk)
    tr["en"][k] = en.replace("{t}", tk)

# ---------- Textos específicos do token (vêm do config) ----------
def add(key, field, joiner=None):
    for lg in ("pt", "en"):
        v = field[lg]
        tr[lg][key] = "".join(f"<p>{p}</p>" for p in v) if isinstance(v, list) else v

add("subtitle", c["subtitle"]); add("blurb", c["blurb"])
add("chart_title", c["chart_title"]); add("how_title", c["how_title"])
add("lore", c["lore"]); add("footer_note", c["footer_note"])
for lg in ("pt", "en"):
    tr[lg]["l_uni"] = tr[lg]["l_pool" if c["uniswap_label"] == "pool" else "l_token"]

# ---------- Gráfico e links ----------
explorer = f"https://worldscan.org/token/{contract}"
holders = f"https://worldchain-mainnet.explorer.alchemy.com/token/{contract}?tab=holders"
if c.get("chart_url"):
    chart_block = f'''<div class="chart-frame">
          <iframe src="{c['chart_url']}" title="Gráfico {tk}" loading="lazy" allowfullscreen></iframe>
        </div>'''
    chart_card = f'''<a href="{c['chart_url']}" target="_blank" rel="noopener noreferrer">
              <span>📈</span> <b data-i18n="l_chart">{tr['pt']['l_chart']}</b><small>Defined.fi</small></a>
            '''
else:
    chart_block, chart_card = "", ""
chart_link = chart_card + f'''<a href="{explorer}" target="_blank" rel="noopener noreferrer">
              <span>🔎</span> <b data-i18n="l_explorer">{tr['pt']['l_explorer']}</b><small>Worldscan</small></a>
            <a href="{holders}" target="_blank" rel="noopener noreferrer">
              <span>👥</span> <b data-i18n="l_holders">{tr['pt']['l_holders']}</b><small>Explorer Alchemy</small></a>
            '''

# ---------- Secção "Sobre" opcional (ex.: Wikipedia) ----------
about_block = ""
if c.get("about"):
    a = c["about"]
    for lg in ("pt", "en"):
        tr[lg]["about_title"] = a["title"][lg]
        tr[lg]["about_text"] = "".join(f"<p>{p}</p>" for p in a["text"][lg])
    links = ""
    for i, l in enumerate(a["links"]):
        for lg in ("pt", "en"):
            tr[lg][f"about_l{i}"] = l["label"][lg]
        links += f'<a href="{l["url"]}" target="_blank" rel="noopener noreferrer" data-i18n="about_l{i}">{l["label"]["pt"]}</a>\n          '
    about_img = f'<div class="about-img"><img src="{c["images"]["about"]}" alt="{c["name"]}" loading="lazy"></div>\n        ' if c["images"].get("about") else ""
    about_block = f'''
    <!-- ============ SOBRE (opcional) ============ -->
    <section class="about" id="vinho">
      <div class="container about-grid">
        {about_img}<div class="about-body">
          <h2 class="section-title" data-i18n="about_title">{tr['pt']['about_title']}</h2>
          <div class="about-text" data-i18n="about_text">{tr['pt']['about_text']}</div>
          <div class="about-links">
            {links}</div>
        </div>
      </div>
    </section>'''

values = {
    "NAME": c["name"], "NAME_UPPER": c["name"].upper(), "TICKER": tk,
    "SUBTITLE": c["subtitle"]["pt"], "OG_DESC": c["og_desc"],
    "CONTRACT": contract, "CONTRACT_SHORT": contract[:5] + "..." + contract[-4:],
    "SITE_URL": c.get("site_url", ""),
    "BUY_URL": c["buy_url"], "UNISWAP_URL": c["uniswap_url"],
    "MINIAPP_URL": c["miniapp_url"], "BOOK_URL": c["book_url"],
    "IMG_LOGO": c["images"]["logo"], "IMG_HERO": c["images"]["hero"], "IMG_LORE": c["images"]["lore"],
    "CHART_BLOCK": chart_block, "CHART_LINK": chart_link, "ABOUT_BLOCK": about_block,
    "SOCIALS": "\n        ".join(
        f'<a href="{u}" target="_blank" rel="noopener noreferrer">{n}</a>' for n, u in c["socials"]),
    "I18N_JSON": json.dumps(tr, ensure_ascii=False).replace("</", "<\\/"),
}
# {{I:chave}} -> data-i18n="chave" ; {{T:chave}} -> texto em português (idioma por defeito)
html = re.sub(r"\{\{I:(\w+)\}\}", r'data-i18n="\1"', html)
html = re.sub(r"\{\{T:(\w+)\}\}", lambda m: tr["pt"][m.group(1)], html)
for k, v in values.items():
    html = html.replace("{{" + k + "}}", v)

left = re.findall(r"\{\{[A-Z_:a-z0-9]+\}\}", html)
if left:
    sys.exit(f"Placeholders por preencher: {left}")
open(out_path, "w", encoding="utf-8").write(html)
print(f"OK: {out_path} gerado a partir de {cfg_path}")

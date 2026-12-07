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
  "card_label": ("Contrato do token ({t} · {c})", "Token contract ({t} · {c})"),
  "warn": ("⚠️ Confirma sempre o contrato antes de comprar. Copia-o só daqui ou dos links oficiais.", "⚠️ Always check the contract before buying. Copy it only from here or from the official links."),
  "l_info": ("Gráfico / Swap", "Chart / Swap"),
  "l_chart": ("Gráfico", "Chart"),
  "l_explorer": ("Explorador", "Explorer"),
  "l_holders": ("Holders", "Holders"),
  "l_token": ("Token", "Token"),
  "l_pool": ("Pool", "Pool"),
  "s1_t": ("Prepara a Carteira", "Set Up Your Wallet"),
  "s1_p": ("Instala a MetaMask ou Rabby.", "Install MetaMask or Rabby."),
  "s2_t": ("Adiciona a Rede", "Add the Network"),
  "s2_p": ("Muda para a rede {c}.", "Switch to the {c} network."),
  "s3_t": ("Carrega o Ouro", "Load Up on Gold"),
  "s3_p": ("Adquire ETH na {c}.", "Get ETH on {c}."),
  "s4_t": ("Faz a Troca", "Make the Swap"),
  "s4_p": ("Usa o link da {d} e troca por {t}.", "Use the {d} link and swap for {t}."),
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

# ---------- Redes (chains) ----------
# Sem "chains" no config: uma só rede (World Chain), com os campos antigos.
chains_cfg = c.get("chains") or [{
    "key": "world", "label": "World Chain", "contract": contract,
    "buy_url": c["buy_url"], "uniswap_url": c["uniswap_url"], "uniswap_label": c["uniswap_label"],
    "chart_url": c.get("chart_url", "")}]
chains = []
for ch in chains_cfg:
    ct = ch["contract"]
    links = []
    if ch.get("chart_url"):
        links.append({"icon": "📈", "key": "l_chart", "small": "Defined.fi", "url": ch["chart_url"]})
    exp = ch.get("explorer_url") or f"https://worldscan.org/token/{ct}"
    links.append({"icon": "🔎", "key": "l_explorer", "small": ch.get("explorer_name", "Worldscan" if ch.get("key", "world") == "world" else "Explorer"), "url": exp})
    hold = ch.get("holders_url") or (f"https://worldchain-mainnet.explorer.alchemy.com/token/{ct}?tab=holders" if ch.get("key", "world") == "world" else "")
    if hold:
        links.append({"icon": "👥", "key": "l_holders", "small": "Explorer Alchemy" if ch.get("key", "world") == "world" else "Holders", "url": hold})
    if ch.get("info_url"):
        links.append({"icon": "📈", "key": "l_info", "small": ch.get("info_name", "Noxa"), "url": ch["info_url"]})
    if ch.get("uniswap_url"):
        links.append({"icon": "🦄", "key": "l_pool" if ch.get("uniswap_label") == "pool" else "l_token", "small": "Uniswap", "url": ch["uniswap_url"]})
    chains.append({"key": ch.get("key", "world"), "label": ch["label"], "contract": ct,
                   "short": ct[:5] + "..." + ct[-4:], "dex": ch.get("dex", "Uniswap"), "buy_url": ch["buy_url"], "chart_url": ch.get("chart_url", ""), "links": links})
first = chains[0]
contract = first["contract"]
for lg in ("pt", "en"):
    tr[lg]["l_uni"] = tr[lg]["l_pool" if chains_cfg[0]["uniswap_label"] == "pool" else "l_token"]
# Renderização estática da 1.ª rede (o JavaScript troca ao escolher outra)
chart_attr = f' src="{first["chart_url"]}"' if first["chart_url"] else ""
chart_hide = "" if first["chart_url"] else ' style="display:none"'
chart_block = f'''<div class="chart-frame" id="chartWrap"{chart_hide}>
          <iframe id="chartFrame"{chart_attr} title="Gráfico {tk}" loading="lazy" allowfullscreen></iframe>
        </div>'''
links_html = "\n            ".join(
    f'<a href="{l["url"]}" target="_blank" rel="noopener noreferrer"><span>{l["icon"]}</span> <b>{tr["pt"][l["key"]]}</b><small>{l["small"]}</small></a>'
    for l in first["links"])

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
    "CONTRACT": contract, "CONTRACT_SHORT": first["short"],
    "SITE_URL": c.get("site_url", ""),
    "BUY_URL": first["buy_url"],
    "MINIAPP_URL": c["miniapp_url"], "BOOK_URL": c["book_url"],
    "IMG_LOGO": c["images"]["logo"], "IMG_HERO": c["images"]["hero"], "IMG_LORE": c["images"]["lore"],
    "CHART_BLOCK": chart_block, "LINKS": links_html, "ABOUT_BLOCK": about_block,
    "CHAINS_JSON": json.dumps(chains, ensure_ascii=False).replace("</", "<\\/"),
    "SOCIALS": "\n        ".join(
        f'<a href="{u}" target="_blank" rel="noopener noreferrer">{n}</a>' for n, u in c["socials"]),
    "I18N_JSON": json.dumps(tr, ensure_ascii=False).replace("</", "<\\/"),
}
# {{I:chave}} -> data-i18n="chave" ; {{T:chave}} -> texto em português (idioma por defeito)
html = re.sub(r"\{\{I:(\w+)\}\}", r'data-i18n="\1"', html)
html = re.sub(r"\{\{T:(\w+)\}\}", lambda m: tr["pt"][m.group(1)].replace("{c}", first["label"]).replace("{d}", first["dex"]), html)
for k, v in values.items():
    html = html.replace("{{" + k + "}}", v)

left = re.findall(r"\{\{[A-Z_:a-z0-9]+\}\}", html)
if left:
    sys.exit(f"Placeholders por preencher: {left}")
open(out_path, "w", encoding="utf-8").write(html)
print(f"OK: {out_path} gerado a partir de {cfg_path}")

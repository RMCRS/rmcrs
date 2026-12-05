"""Applique ou retire la promotion dans index.html selon la date du jour (heure de Montréal).
La promo vient du secret GitHub PROMO (JSON), jamais du dépôt public :
{"debut":"2026-12-10","fin":"2026-12-31","titre":"Promo des Fêtes",
 "prix":{"ECAM29043SB":"599,99 $", ...}}
Sans secret, ou hors des dates : prix habituels. Le script peut tourner tous les jours sans effet de bord."""
import json, os, re, sys, datetime
from zoneinfo import ZoneInfo
F = sys.argv[1] if len(sys.argv) > 1 else "index.html"
html = open(F, encoding="utf-8").read()
today = datetime.datetime.now(ZoneInfo("America/Montreal")).date()
if os.environ.get("PROMO_DATE"): today = datetime.date.fromisoformat(os.environ["PROMO_DATE"])
try: promo = json.loads(os.environ.get("PROMO") or "{}")
except json.JSONDecodeError: sys.exit("Secret PROMO illisible (JSON invalide).")
active = bool(promo) and datetime.date.fromisoformat(promo["debut"]) <= today <= datetime.date.fromisoformat(promo["fin"])
prix = promo.get("prix", {}) if active else {}
MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
def jour(d): d = datetime.date.fromisoformat(d); return f"{d.day}{'er' if d.day==1 else ''} {MOIS[d.month-1]}"

def card(m):
    b = m.group(0)
    reg = re.search(r'data-regular="([^"]+)"', b).group(1)
    code = re.search(r'class="product-name">([^<]+)<', b).group(1).split()[0].strip("*")
    if code in prix:
        badge = f'<div class="product-badge sale">Neuf · {promo.get("titre","Promo")}</div>'
        price = f'<div class="product-price"><s class="price-old">{reg}</s> <span class="price-sale">{prix[code]}</span> <span class="taxes">+ taxes</span></div>'
    else:
        badge = '<div class="product-badge">Neuf</div>'
        price = f'<div class="product-price">{reg} <span class="taxes">+ taxes</span></div>'
    b = re.sub(r'<div class="product-badge[^"]*">[^<]*</div>', badge, b, count=1)
    b = re.sub(r'<div class="product-price">.*?<span class="taxes">\+ taxes</span></div>', price, b, count=1, flags=re.S)
    return b
new = re.sub(r'<div class="product-card" data-regular=.*?\n      </div>\n', card, html, flags=re.S)
show = active and any(c in prix for c in re.findall(r'class="product-name">([^<\s*]+)', html))
titre = f'{promo["titre"]} : du {jour(promo["debut"])} au {jour(promo["fin"])} inclusivement' if show else "Promotion"
new = re.sub(r'<strong id="promo-titre">[^<]*</strong>', f'<strong id="promo-titre">{titre}</strong>', new)
new = re.sub(r'<div class="promo-banner" id="promo-banner"[^>]*>', '<div class="promo-banner" id="promo-banner">' if show else '<div class="promo-banner" id="promo-banner" style="display:none">', new)
inconnus = sorted(set(prix) - set(re.findall(r'class="product-name">([^<\s*]+)', html)))
if inconnus: print("Modèles du secret absents du site (ignorés) :", ", ".join(inconnus))
print(f"{today} : promo {'ACTIVE' if show else 'inactive'}")
if new != html: open(F, "w", encoding="utf-8").write(new); print("index.html modifié")
else: print("Aucun changement")

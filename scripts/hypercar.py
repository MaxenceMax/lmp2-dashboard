"""Ajoute la gestion de l'énergie hybride à la page principale de droite (TyresBrakes.djson, écran Race).

En hypercar hybride seulement :
  - la grande case FUEL MARGIN devient BATTERY : charge en %, badge DEPLOY / REGEN / IDLE, jauge ;
  - la rangée OIL / WATER devient MARGIN (marge carburant en tours), en plus petit.
Hors hypercar, la page ne change pas. Les alertes OIL HOT / WATER HOT du bandeau restent actives.

Données (télémétrie de base du jeu, comme les températures de pneus) :
  - mBatteryChargeFraction      charge de la batterie, 0 à 1 ;
  - mElectricBoostMotorState    0 pas de moteur électrique, 1 inactif, 2 déploiement, 3 récupération.

Rejouable : le script défait sa propre modification avant de la refaire.
Positions : celles du mock (mock-dashboard.html), moins l'origine du widget (885, 136).

Usage : python3 scripts/hypercar.py   (puis python3 scripts/variante_a55.py)
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ecran_accueil import BLACK, GREEN, BLUE, ORANGE, WHITE, layer, ncalc, rect, text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WIDGET = ROOT / "dash-max-lmp2" / "TyresBrakes.djson"
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
TEL = "GameRawData.CurrentPlayerTelemetry."
SOC = f"[{TEL}mBatteryChargeFraction]*100"
ERS = f"[{TEL}mElectricBoostMotorState]"
IDLE_BG = "#FF1C2029"
TRACK = "#FF1C2029"

# hypercar hybride : catégorie « Hypercar » et moteur électrique présent
HYPER = ("var c=String($prop('CarClass')||'').toLowerCase();"
         f"return c.indexOf('hyper')>=0&&$prop('{TEL}mElectricBoostMotorState')>0;")
REPLACED = ["LBL MARGIN", "MARGIN#", "LBL OIL", "OIL#", "LBL WATER", "WATER#"]
STD, HY = "Hors hypercar", "Hypercar"


def jsbool(body):
    return {"Formula": {"JSExt": 0, "Interpreter": 1, "Expression": body}, "Mode": 2}


def soc_color():
    return {"Formula": {"Expression": SOC}, "StartColor": "#FFFF2D2D", "EnableMiddleColor": True,
            "MiddleColor": "#FFFFD400", "MiddleColorValue": 40.0, "EndColor": "#FF2EE66B",
            "StartColorValue": 20.0, "EndColorValue": 41.0, "Mode": 4}


def badge(label, state_expr, fill, ink):
    vis = ncalc(state_expr)
    return layer("Badge " + label, [rect("Badge " + label + " fond", 240, 164, 160, 40, fill, 20),
                                    text("Badge " + label + " texte", 240, 164, 160, 40, label, 26, ink, 1)],
                 Visible=vis)


def gauge(name, left, top, width, height):
    return {"$type": NS + "LinearGaugeItem, SimHub.Plugins", "IsLinearGauge": True, "GaugeOrientation": 0,
            "GaugeAlignment": 0, "AutoSize": False, "GaugeColor": "#FF2EE66B", "AlternateGaugeColor": "#FF008000",
            "UseAlternateStyle": False, "Minimum": 0.0, "Maximum": 100.0, "Value": 64.0, "Steps": 0.0,
            "PAW": 120.0, "BackgroundColor": "#00FFFFFF", "Height": float(height), "Left": float(left),
            "Top": float(top), "Visible": True, "BlinkPhasisInverted": False, "Width": float(width), "Name": name,
            "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0,
            "Bindings": {"Value": ncalc(SOC), "GaugeColor": soc_color()}}


def hypercar_layer(margin_value):
    margin = copy.deepcopy(margin_value)
    margin.update(Name="MARGIN HY#", Left=220.0, Top=444.0, Width=220.0, Height=72.0, FontSize=54.0,
                  HorizontalAlignment=0)
    return layer(HY, [
        text("LBL BATTERY", 40, 166, 200, 36, "BATTERY", 28, ORANGE, 0),
        badge("IDLE", f"{ERS} != 2 and {ERS} != 3", IDLE_BG, WHITE),
        badge("DEPLOY", f"{ERS} = 2", GREEN, BLACK),
        badge("REGEN", f"{ERS} = 3", BLUE, BLACK),
        text("SOC#", 0, 192, 440, 140, "64%", 128, "#FF2EE66B", 1,
             Text=ncalc(f"format({SOC}, '0') + '%'"), TextColor=soc_color()),
        rect("Jauge batterie fond", 40, 334, 360, 10, TRACK, 5),
        gauge("Jauge batterie", 40, 334, 360, 10),
        text("LBL MARGIN HY", 0, 444, 208, 72, "MARGIN", 27, ORANGE, 2),
        margin,
    ], Visible=jsbool(HYPER))


def apply(d):
    items = d["Screens"][0]["Items"]
    # défaire une version précédente
    out = []
    for it in items:
        if it.get("Name") == STD:
            out.extend(it["Childrens"])
        elif it.get("Name") != HY:
            out.append(it)
    items[:] = out

    names = [i.get("Name") for i in items]
    first = min(names.index(n) for n in REPLACED)
    moved = [i for i in items if i.get("Name") in REPLACED]
    margin_value = next(i for i in moved if i["Name"] == "MARGIN#")
    rest = [i for i in items if i.get("Name") not in REPLACED]
    std = layer(STD, moved, Visible=jsbool(HYPER.replace("return ", "return !(", 1)[:-1] + ");"))
    rest[first:first] = [std, hypercar_layer(margin_value)]
    items[:] = rest


if __name__ == "__main__":
    raw = WIDGET.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    d = json.loads(raw.decode("utf-8-sig"))
    apply(d)
    WIDGET.write_bytes((b"\xef\xbb\xbf" if bom else b"")
                       + json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    print("Race :", [i.get("Name") for i in d["Screens"][0]["Items"]])

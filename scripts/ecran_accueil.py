"""Reconstruit l'écran d'accueil et l'animation de démarrage dans dash-max-lmp2.djson.

Trois surcouches (overlays) remplacent l'ancien écran « IGN OFF / IGN ON » :
  - IGN OFF       contact coupé : LMP2, infos de séance, PRESS IGNITION ;
  - IGN ON        contact mis, moteur arrêté : PRESS START, auto-test de 400 ms ;
  - ENGINE START  démarrage moteur : animation de 2,3 s puis ouverture sur le dashboard.

Le script est rejouable : il remplace ces trois surcouches à chaque passage.
Les positions sont celles du mock (mock-dashboard.html, calque #boot).

Usage : python3 scripts/ecran_accueil.py
"""
import copy
import json
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DJSON = ROOT / "dash-max-lmp2" / "dash-max-lmp2.djson"
RESSOURCES = ROOT / "dash-max-lmp2" / "dash-max-lmp2.djson.ressources"
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."

ORANGE, WHITE, BLACK = "#FFFF8000", "#FFFFFFFF", "#FF000000"
GREEN, RED, BLUE = "#FF2EE66B", "#FFFF2D2D", "#FF1FA2FF"
SLAT_OFF, PILL_OFF, PILL_EDGE, DIVIDER = "#FF1C2029", "#FF1C2029", "#FF3B4250", "#FF2A2F3A"

N_SLATS = 40
ENGINE_ON_RPM = 300  # au-dessus : le moteur tourne

# --- temps écoulé dans la surcouche (ms), propre à chaque formule -------------
# Chaque formule SimHub a son propre `root`. Elle n'est évaluée que pendant que la
# surcouche est affichée : une pause de plus de 500 ms remet donc le chrono à zéro.
CHRONO = (
    "var n=Date.now();if(!root.l||n-root.l>500)root.t0=n;root.l=n;var t=n-root.t0;"
    "function ez(x){return x<=0?0:x>=1?1:1-Math.pow(1-x,3);}"
    "function ei(x){return x<=0?0:x>=1?1:x*x*x;}"
)
# niveau de régime de l'animation (0..1) et flashs à plein régime
NIVEAU = (
    "var v=t<700?ez(t/700):t<1100?1:1-ei((t-1100)/500);"
    "var f=t>=700&&t<1100&&Math.floor((t-700)/100)%2==1;"
)


def js(body):
    return {"Formula": {"JSExt": 0, "Interpreter": 1, "Expression": CHRONO + body}, "Mode": 2}


def ncalc(expr):
    return {"Formula": {"Expression": expr}, "Mode": 2}


def base(name, left, top, width, height):
    return {"Height": float(height), "Left": float(left), "Top": float(top), "Visible": True,
            "BlinkPhasisInverted": False, "Width": float(width), "Name": name,
            "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}


def rect(name, left, top, width, height, color, radius=0, **bind):
    it = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True,
          "BackgroundColor": color,
          "BorderStyle": {"BorderTop": 0, "BorderBottom": 0, "BorderLeft": 0, "BorderRight": 0,
                          "RadiusTopLeft": radius, "RadiusTopRight": radius,
                          "RadiusBottomLeft": radius, "RadiusBottomRight": radius}}
    it.update(base(name, left, top, width, height))
    if bind:
        it["Bindings"] = bind
    return it


def text(name, left, top, width, height, value, size, color, align=0, blink=0, **bind):
    it = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": "Oxanium",
          "FontWeight": "Bold", "FontSize": float(size), "Text": value, "TextColor": color,
          "HorizontalAlignment": align, "VerticalAlignment": 1, "BackgroundColor": "#00FFFFFF"}
    it.update(base(name, left, top, width, height))
    if blink:
        it.update(BlinkEnabled=True, BlinkDelay=float(blink))
    if bind:
        it["Bindings"] = bind
    return it


def layer(name, children, **bind):
    it = {"$type": NS + "Layer, SimHub.Plugins", "Group": True, "Repetitions": 0,
          "Childrens": children, "Visible": True, "BlinkPhasisInverted": False, "Name": name,
          "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}
    if bind:
        it["Bindings"] = bind
    return it


# --- blocs de l'écran ---------------------------------------------------------
def slat_geom(i):
    h = round(24 + 96 * (i / (N_SLATS - 1)) ** 1.4)
    return 60 + i * 30.5, 560 - h, 22, h


def slat_color(i):
    return GREEN if i < N_SLATS * .2 else RED if i < N_SLATS * .7 else BLUE


def slats_off():
    return layer("Rampe eteinte", [rect(f"Lamelle {i+1} off", *slat_geom(i), SLAT_OFF, 3)
                                   for i in range(N_SLATS)])


def slats_on(visible_for):
    """visible_for(i) -> binding Visible de la lamelle i (ou None : toujours visible)."""
    items = []
    for i in range(N_SLATS):
        b = visible_for(i)
        items.append(rect(f"Lamelle {i+1} on", *slat_geom(i), slat_color(i), 3,
                          **({"Visible": b} if b else {})))
    return items


def pill(name, left, state):
    edge, fill, ink = {"off": (PILL_EDGE, PILL_OFF, WHITE),
                       "on": (GREEN, GREEN, BLACK),
                       "wait": (ORANGE, BLACK, ORANGE)}[state]
    return layer(name, [rect(name + " bord", left, 604, 250, 72, edge, 36),
                        rect(name + " fond", left + 3, 607, 244, 66, fill, 33),
                        text(name + " texte", left, 604, 250, 72, name.split()[-1], 30, ink, 1)])


def hero(**left_bind):
    return text("LMP2", 52, 150, 640, 250, "LMP2", 236, ORANGE, 0, **left_bind)


def info(shift=None):
    """Infos de séance. shift : expression JS du décalage horizontal (sortie à droite)."""
    def mv(x):
        return {"Left": js(f"return {x}+{shift};")} if shift else {}
    return [
        rect("Separation", 740, 168, 3, 224, DIVIDER, **mv(740)),
        text("Circuit", 770, 160, 510, 60, "Circuit de la Sarthe", 46, WHITE, 0,
             Text=ncalc("[TrackName]"), **mv(770)),
        text("Seance", 770, 222, 510, 50, "RACE", 34, ORANGE, 0,
             Text=ncalc("[SessionTypeName]"), **mv(770)),
        text("AIR", 770, 312, 90, 70, "AIR", 26, ORANGE, 0, **mv(770)),
        text("Air", 850, 312, 150, 70, "22°", 46, WHITE, 0,
             Text=ncalc("format([AirTemperature],'0') + '°'"), **mv(850)),
        text("TRACK", 1010, 312, 110, 70, "TRACK", 26, ORANGE, 0, **mv(1010)),
        text("Piste", 1120, 312, 160, 70, "29°", 46, WHITE, 0,
             Text=ncalc("format([RoadTemperature],'0') + '°'"), **mv(1120)),
    ]


def line(**bind):
    return rect("Trait", 60, 126, 640, 3, ORANGE, **bind)


def leds(rpm_layer, lit_visible):
    """Copie des LED de régime : éteintes + allumées (lit_visible(i) pour la LED i, 0..9)."""
    off = copy.deepcopy(rpm_layer["Childrens"][0])
    lit = []
    for i, src in enumerate(rpm_layer["Childrens"][1:11]):
        l = copy.deepcopy(src)
        b = lit_visible(i)
        if b:
            l["Bindings"] = {"Visible": b}
        else:
            l.pop("Bindings", None)
        lit.append(l)
    return off, lit


# --- surcouches -----------------------------------------------------------------
def screen(template, name, trigger, items, background=BLACK):
    s = copy.deepcopy(template)
    s.update(Name=name, ScreenId=s.get("ScreenId") or str(uuid.uuid4()), Items=items,
             OverlayTriggerExpression=trigger, BackgroundColor=background,
             InGameScreen=False, IdleScreen=False, PitScreen=False, IsOverlayLayer=True)
    return s


def build(d):
    screens = d["Screens"]
    rpm = next(i for i in screens[0]["Items"] if i.get("Name") == "RPM LEDs")
    tpl = next(s for s in screens if s.get("IsOverlayLayer"))
    ids = {s["Name"]: s["ScreenId"] for s in screens}

    # IGN OFF : contact coupé
    off_leds, _ = leds(rpm, lambda i: None)
    ign_off = screen(tpl, "IGN OFF", {"Expression": "![EngineIgnitionOn]"}, [
        layer("Accueil", [off_leds, line(), hero(), *info(), slats_off(),
                          pill("Voyant IGNITION", 60, "wait"), pill("Voyant ENGINE", 330, "off"),
                          text("Consigne", 640, 596, 640, 88, "PRESS IGNITION", 62, WHITE, 2, blink=600)]),
    ])
    ign_off["ScreenId"] = ids.get("IGN OFF", ign_off["ScreenId"])

    # IGN ON : contact mis, moteur arrêté ; auto-test 400 ms à la mise du contact
    test = ncalc("changed(400, [EngineIgnitionOn])")
    on_off_leds, on_lit = leds(rpm, lambda i: None)
    ign_on = screen(tpl, "IGN ON",
                    {"Expression": f"[EngineIgnitionOn] and [Rpms] < {ENGINE_ON_RPM}"}, [
        layer("Accueil", [on_off_leds, line(), hero(), *info(), slats_off(),
                          pill("Voyant IGNITION", 60, "on"), pill("Voyant ENGINE", 330, "wait"),
                          text("Consigne", 640, 596, 640, 88, "PRESS START", 62, WHITE, 2, blink=600)]),
        layer("Auto-test", [*on_lit, *slats_on(lambda i: None)], Visible=test),
    ])
    ign_on["ScreenId"] = ids.get("IGN ON", ign_on["ScreenId"])

    # ENGINE START : animation de démarrage (2,3 s), fond transparent pour l'ouverture
    trigger = {"JSExt": 0, "Interpreter": 1, "Expression":
               f"var n=Date.now();if(!($prop('Rpms')>{ENGINE_ON_RPM})){{root.t0=null;return false;}}"
               "if(root.t0==null)root.t0=n;return n-root.t0<2300;"}
    st_off, st_lit = leds(rpm, lambda i: js(NIVEAU + f"return !f&&{i}<Math.round(v*10);"))
    rideau = "var c=ez((t-1700)/600);"
    sortie = "ei((t-1100)/450)"
    start = screen(tpl, "ENGINE START", trigger, [
        rect("Rideau gauche", 0, 0, 680, 720, BLACK, Left=js(rideau + "return -680*c;")),
        rect("Rideau droit", 660, 0, 680, 720, BLACK, Left=js(rideau + "return 660+680*c;")),
        line(Left=js("return 60-20*ez((t-1300)/400);"),
             Width=js("return 640+620*ez((t-1300)/400);"),
             Visible=js("return t<1900;")),
        hero(Left=js(f"return 52-760*{sortie};")),
        layer("Infos", info(shift=f"640*{sortie}")),
        layer("LED", [st_off, *st_lit], Visible=js("return t<1700;")),
        layer("Rampe", [slats_off(), *slats_on(lambda i: js(NIVEAU + f"return !f&&{i}<Math.round(v*{N_SLATS});"))],
              Visible=js("return t<1600;")),
        layer("Voyants", [pill("Voyant IGNITION", 60, "on"), pill("Voyant ENGINE", 330, "on"),
                          text("Consigne", 640, 596, 640, 88, "ENGINE ON", 62, WHITE, 2)],
              Visible=js("return t<1100;")),
    ], background="#00000000")
    start["ScreenId"] = ids.get("ENGINE START", str(uuid.uuid4()))

    d["Screens"] = [s for s in screens if s["Name"] not in ("IGN OFF", "IGN ON", "ENGINE START")]
    d["Screens"] += [ign_off, ign_on, start]

    # les deux anciennes images (logo d'un tiers, capture de l'ancien dashboard) ne servent plus
    old = {"LMP2 LMU.cosworth", "LMP2_IGNON"}
    d["Images"] = [i for i in d["Images"] if i["Name"] not in old]
    return old


def drop_images(names):
    with zipfile.ZipFile(RESSOURCES) as z:
        keep = [(i, z.read(i)) for i in z.infolist() if Path(i.filename).stem not in names]
    with zipfile.ZipFile(RESSOURCES, "w", zipfile.ZIP_DEFLATED) as z:
        for info_, data in keep:
            z.writestr(info_, data)


if __name__ == "__main__":
    raw = DJSON.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    d = json.loads(raw.decode("utf-8-sig"))
    old = build(d)
    out = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    DJSON.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
    drop_images(old)
    print("écrans :", [s["Name"] for s in d["Screens"]])

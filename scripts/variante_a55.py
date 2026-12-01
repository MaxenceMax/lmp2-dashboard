"""Génère la variante Galaxy A55 pleine largeur : dash-max-lmp2-a55/ et dash-max-lmp2-a55.simhubdash.

L'écran du A55 en paysage (2340×1080) ramené à 720 px de haut fait 1560 px de large. Le dashboard
de base (1340×720) y laisse deux bandes noires. La variante élargit horizontalement toutes les
positions et largeurs de 1560/1340, sans toucher aux hauteurs ni aux tailles de police : les
colonnes prennent de l'air et le rapport reste au centre. Les sous-dashboards (pages de droite,
chrono) suivent, et l'écran d'accueil est reconstruit au même facteur.

Le dashboard de base reste la source : retoucher dash-max-lmp2/ (ou scripts/ecran_accueil.py),
puis relancer ce script.

Usage : python3 scripts/variante_a55.py
"""
import json
import shutil
import sys
import uuid
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecran_accueil  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC, NAME = ROOT / "dash-max-lmp2", "dash-max-lmp2"
DST, VNAME = ROOT / "dash-max-lmp2-a55", "dash-max-lmp2-a55"
WIDTH = 1560
K = WIDTH / 1340


def widen(o):
    """Élargit Left et Width de tous les éléments, sous-éléments compris."""
    if isinstance(o, dict):
        if "$type" in o:
            for key in ("Left", "Width"):
                if isinstance(o.get(key), (int, float)):
                    o[key] = round(o[key] * K, 2)
        for v in o.values():
            widen(v)
    elif isinstance(o, list):
        for v in o:
            widen(v)


def load(path):
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8-sig")), raw.startswith(b"\xef\xbb\xbf")


def save(path, d, bom):
    out = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out)


def stable_id(seed):
    # identifiant fixe d'une génération à l'autre : SimHub reconnaît le même dashboard
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "lmp2-dashboard/" + seed))


def main():
    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns(".DS_Store"))
    for f in DST.glob(NAME + ".djson*"):
        f.rename(DST / f.name.replace(NAME, VNAME, 1))

    # sous-dashboards : pages de droite et chrono
    for sub in ("TyresBrakes.djson", "LaptimeBestLap.djson"):
        d, bom = load(DST / sub)
        d["BaseWidth"] = round(d["BaseWidth"] * K)
        if isinstance(d.get("Metadata", {}).get("Width"), (int, float)):
            d["Metadata"]["Width"] = round(d["Metadata"]["Width"] * K)
        d["Id"] = stable_id(VNAME + "/" + sub)
        widen(d["Screens"])
        save(DST / sub, d, bom)

    # dashboard principal
    main_path = DST / (VNAME + ".djson")
    d, bom = load(main_path)
    d["BaseWidth"] = WIDTH
    d["Id"] = stable_id(VNAME)
    d["Metadata"].update(Title=VNAME, Width=float(WIDTH))
    widen(d["Screens"])
    ecran_accueil.SX = K  # l'écran d'accueil est reconstruit à la nouvelle largeur
    ecran_accueil.build(d)
    save(main_path, d, bom)

    meta_path = DST / (VNAME + ".djson.metadata")
    meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
    meta.update(Title=VNAME, Width=float(WIDTH))
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # archive à importer dans SimHub
    archive = ROOT / (VNAME + ".simhubdash")
    archive.unlink(missing_ok=True)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(DST.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(ROOT).as_posix())
    print(f"{VNAME} : {WIDTH}×720, facteur {K:.4f}, {archive.name} écrit")


if __name__ == "__main__":
    main()

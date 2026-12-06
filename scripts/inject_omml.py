#!/usr/bin/env python3
"""Inject the native OMML modularity equation into a deckcraft-built PPTX.

Standalone extraction of the post-processing step from scripts/make_deck.py
(deckcraft-cli has no equation command). Run after every deckcraft rebuild:

    python3 scripts/inject_omml.py deck/final-deck.pptx

The equation is appended to the slide containing the sentinel text
'The formula, and the number it gives us' (deck.cmds slide 10).
"""
import re
import sys
import zipfile
import shutil

OMML_MODULARITY = (
    '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<m:r><m:rPr><m:sty m:val="p"/></m:rPr><a:rPr lang="en-US" sz="1600" b="1">'
    '<a:solidFill><a:srgbClr val="D97757"/></a:solidFill></a:rPr><m:t>Q=</m:t></m:r>'
    # Q = sum over communities c of [ l_c/m - (d_c/2m)^2 ]
    '<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub>'
    '<m:sup><m:r><a:rPr lang="en-US" sz="1400"/><m:t/></m:r></m:sup>'
    '<m:e><m:d><m:dPr><m:begChr m:val="["/><m:endChr m:val="]"/></m:dPr><m:e>'
    '<m:f><m:num><m:sSub><m:e><m:r><a:rPr lang="en-US" sz="1400"/><m:t>l</m:t></m:r></m:e>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub></m:sSub></m:num>'
    '<m:den><m:r><a:rPr lang="en-US" sz="1400"/><m:t>m</m:t></m:r></m:den></m:f>'
    '<m:r><a:rPr lang="en-US" sz="1400"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr><m:t>−</m:t></m:r>'
    '<m:sSup><m:e><m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr><m:e>'
    '<m:f><m:num><m:sSub><m:e><m:r><a:rPr lang="en-US" sz="1400"/><m:t>d</m:t></m:r></m:e>'
    '<m:sub><m:r><a:rPr lang="en-US" sz="1400"/><m:t>c</m:t></m:r></m:sub></m:sSub></m:num>'
    '<m:den><m:r><a:rPr lang="en-US" sz="1400"/><m:t>2m</m:t></m:r></m:den></m:f>'
    '</m:e></m:d></m:e><m:sup><m:r><a:rPr lang="en-US" sz="1400"/><m:t>2</m:t></m:r></m:sup></m:sSup>'
    '</m:e></m:d></m:e></m:nary></m:oMath>'
)

SENTINEL = "The formula, and the number it gives us"


def inject_omml(pptx_path: str) -> None:
    """Insert the modularity equation as a native equation box on the method slide."""
    from lxml import etree

    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    ns_m = "http://schemas.openxmlformats.org/officeDocument/2006/math"

    tmp = pptx_path + ".tmp"
    with zipfile.ZipFile(pptx_path) as zin:
        items = zin.infolist()
        data = {i.filename: zin.read(i.filename) for i in items}

    target = None
    for name in list(data):
        m = re.match(r"ppt/slides/slide(\d+)\.xml$", name)
        if not m:
            continue
        xml = data[name].decode("utf-8")
        if SENTINEL in xml:
            target = name
            break
    if target is None:
        print("OMML: sentinel slide not found; skipped")
        return

    root = etree.fromstring(data[target])
    sp_tree = root.find(f"{{{ns_p}}}cSld/{{{ns_p}}}spTree")

    max_id = 0
    sentinel_off_y = 200
    for sp in sp_tree.iter(f"{{{ns_p}}}sp"):
        cNvPr = sp.find(f".//{{{ns_p}}}nvSpPr/{{{ns_p}}}cNvPr")
        if cNvPr is not None:
            try:
                max_id = max(max_id, int(cNvPr.get("id")))
            except (TypeError, ValueError):
                pass
        txt = "".join(t.text or "" for t in sp.iter(f"{{{ns_a}}}t"))
        if SENTINEL in txt:
            off = sp.find(f".//{{{ns_a}}}off")
            if off is not None:
                sentinel_off_y = int(off.get("y"))
    for pic in sp_tree.iter(f"{{{ns_p}}}pic"):
        cNvPr = pic.find(f".//{{{ns_p}}}nvPicPr/{{{ns_p}}}cNvPr")
        if cNvPr is not None:
            try:
                max_id = max(max_id, int(cNvPr.get("id")))
            except (TypeError, ValueError):
                pass

    cap_xml = (
        f'<p:sp xmlns:p="{ns_p}" xmlns:a="{ns_a}">'
        f'<p:nvSpPr><p:cNvPr id="{max_id + 1}" name="Formula Caption"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="730000" y="{sentinel_off_y + 420000}"/>'
        f'<a:ext cx="4600000" cy="420000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/><a:p><a:r>'
        f'<a:rPr lang="en-US" sz="1200"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr>'
        f'<a:t>Modularity — the quantity Louvain maximizes:</a:t></a:r></a:p></p:txBody></p:sp>'
    )
    math_sp_xml = (
        f'<p:sp xmlns:p="{ns_p}" xmlns:a="{ns_a}" xmlns:m="{ns_m}">'
        f'<p:nvSpPr><p:cNvPr id="{max_id + 2}" name="Modularity Equation"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="680000" y="{sentinel_off_y + 900000}"/>'
        f'<a:ext cx="4600000" cy="800000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/>'
        f'<a:p><a:r><a:rPr lang="en-US" sz="1600"/></a:r>'
        f'<m:oMathPara><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
        + OMML_MODULARITY +
        '</m:oMathPara></a:p></p:txBody></p:sp>'
    )

    sp_tree.append(etree.fromstring(cap_xml))
    sp_tree.append(etree.fromstring(math_sp_xml))
    data[target] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in items:
            zout.writestr(info, data[info.filename])
    shutil.move(tmp, pptx_path)
    print(f"OMML: native equation injected into {target}")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "deck/final-deck.pptx"
    inject_omml(path)

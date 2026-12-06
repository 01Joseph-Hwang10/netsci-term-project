#!/usr/bin/env python3
"""Inject the native OMML modularity equation into a deckcraft-built PPTX.

Standalone extraction of the post-processing step from scripts/make_deck.py
(deckcraft-cli has no equation command). Pipeline order:

    deckcraft-cli run --cmd-file deck/deck.cmds                 # build 28 slides
    deckcraft-cli run --in deck/final-deck.pptx \
        --cmd 'slide.reuse={"path":"deck/contributions-slide.pptx",\
        "keepFormatting":true,"at":28}' --save deck/final-deck.pptx
    deckcraft-cli run --in deck/final-deck.pptx --cmd 'file.export=...'  # PDF/PNG/GIF
    python3 scripts/inject_omml.py deck/final-deck.pptx         # LAST — deckcraft
                               # re-saves strip m:oMath, and deckcraft's renderer
                               # flattens equations to raw text in exports

The equation lands on the slide containing the sentinel text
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
CAPTION_NAME = "Formula Caption"
EQ_NAME = "Modularity Equation"


def inject_omml(pptx_path: str) -> None:
    """Insert the modularity equation as a native equation box on the method slide.

    Idempotent: if the equation shape already exists, do nothing; stale
    caption-only shapes left behind by a deckcraft re-save (which strips
    m:oMath but keeps plain text boxes) are removed first.

    The equation is wrapped in <a14:m> — the Microsoft Office 2010 DrawingML
    extension PowerPoint itself uses to embed OMML inside <a:p>. A bare
    <m:oMathPara> is not part of the ECMA-376 EG_TextRun group and makes
    PowerPoint reject the file, and so does an <a:r> without <a:t>.
    """
    from lxml import etree

    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    ns_m = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    ns_a14 = "http://schemas.microsoft.com/office/drawing/2010/main"
    ns_mc = "http://schemas.openxmlformats.org/markup-compatibility/2006"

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

    # Idempotency: skip if the equation is already there; drop stale caption
    # shapes (kept by deckcraft re-saves) whose equation was stripped.
    stale = []
    have_eq = False
    for sp in list(sp_tree.iter(f"{{{ns_p}}}sp")):
        name = sp.find(f".//{{{ns_p}}}nvSpPr/{{{ns_p}}}cNvPr")
        if name is None:
            continue
        if name.get("name") == EQ_NAME:
            have_eq = True
        elif name.get("name") == CAPTION_NAME:
            stale.append(sp)
    if have_eq:
        print("OMML: equation already present; skipped")
        return
    for sp in stale:
        sp_tree.remove(sp)
    if stale:
        print(f"OMML: removed {len(stale)} stale caption shape(s)")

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
        f'<p:nvSpPr><p:cNvPr id="{max_id + 1}" name="{CAPTION_NAME}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="730000" y="{sentinel_off_y + 420000}"/>'
        f'<a:ext cx="4600000" cy="420000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/><a:p><a:r>'
        f'<a:rPr lang="en-US" sz="1200"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr>'
        f'<a:t>Modularity — the quantity Louvain maximizes:</a:t></a:r></a:p></p:txBody></p:sp>'
    )
    math_sp_xml = (
        f'<p:sp xmlns:p="{ns_p}" xmlns:a="{ns_a}" xmlns:m="{ns_m}" xmlns:a14="{ns_a14}" xmlns:mc="{ns_mc}">'
        f'<p:nvSpPr><p:cNvPr id="{max_id + 2}" name="{EQ_NAME}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="680000" y="{sentinel_off_y + 900000}"/>'
        f'<a:ext cx="4600000" cy="800000"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/>'
        # PowerPoint-native pattern: real OMML equation for readers that know
        # a14 (PowerPoint), readable plain text for everyone else (deckcraft,
        # LibreOffice, Quick Look). A bare <m:oMathPara> in <a:p> is not part
        # of ECMA-376 EG_TextRun and makes PowerPoint reject the file.
        f'<a:p><mc:AlternateContent>'
        f'<mc:Choice Requires="a14">'
        f'<a14:m><m:oMathPara><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
        + OMML_MODULARITY +
        '</m:oMathPara></a14:m>'
        f'</mc:Choice>'
        f'<mc:Fallback>'
        f'<a:r><a:rPr lang="en-US" sz="1600" i="1"><a:solidFill><a:srgbClr val="C3C0B6"/></a:solidFill></a:rPr>'
        f'<a:t>Q = \u03a3_c [ l_c/m \u2212 (d_c/2m)\u00b2 ]</a:t></a:r>'
        f'</mc:Fallback>'
        f'</mc:AlternateContent></a:p></p:txBody></p:sp>'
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

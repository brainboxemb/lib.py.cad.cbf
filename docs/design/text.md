# Detailed design: text

The ideas are in [text](../architecture/text.md). [How to read this](README.md).

### DESIGN-TEXT-01. The letters without a font

| | |
| --- | --- |
| SolidCraft 0.77.0 | has Liberation Sans inside, without bold letters |
| MitCAD 0.98.0 | has Droid Sans inside, and takes outlines that we give |
| Choice | Liberation Sans. **CBF adds this** in MitCAD: it gives the outlines of the letters |
| Refused | `bold` without a font, and letters of which two parts cross, because SolidCraft leaves out where they cross |
| Not chosen | an author who must always name a font; then a model does not work on every computer |
| Shown by | [PROBE-TEXT-01](../../probes/text_solidcraft.py), [PROBE-TEXT-02](../../probes/text_mitcad.py) |

### DESIGN-TEXT-02. The size and the place of a text

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: the height of a capital, an end of the line, and the middle of a capital |
| MitCAD 0.98.0 | native: the same, when we ask for it. By itself it begins at the ink and moves letters closer together |
| Choice | what SolidCraft does. The middle is at the origin, unless you give `align` |
| Not chosen | moving letters closer together; SolidCraft cannot do it |
| Shown by | [PROBE-TEXT-01](../../probes/text_solidcraft.py), [PROBE-TEXT-02](../../probes/text_mitcad.py) |

### DESIGN-TEXT-03. The holes in letters

| | |
| --- | --- |
| SolidCraft 0.77.0 | keeps them open, but not when a letter is repeated, mirrored or crossed by another |
| MitCAD 0.98.0 | gives them as areas, and tells that they are holes. It does not repeat a text |
| Choice | **CBF adds this**: a sketch for every text and every copy, and in MitCAD only the areas that are letters |
| Refused | `mirror` on the sketch |
| Shown by | [PROBE-TEXT-01](../../probes/text_solidcraft.py), [PROBE-TEXT-02](../../probes/text_mitcad.py) |

### DESIGN-TEXT-04. A font that is not installed

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses it, and takes a font file too |
| MitCAD 0.98.0 | takes another font with a warning, and refuses to read a font file |
| Choice | **Refused** in both, and so is a font file |
| Later | a character that the font does not have; MitCAD does not tell, so there CBF does not see it ([#63](https://github.com/brainboxemb/lib.py.cad.cbf/issues/63)) |
| Shown by | [PROBE-TEXT-01](../../probes/text_solidcraft.py), [PROBE-TEXT-02](../../probes/text_mitcad.py) |

---
id: ARCH-TEXT-01
title: A text is a 2D shape, with the same letters in every program
status: accepted
proven_by:
  - PROBE-TEXT-01
  - PROBE-TEXT-02
  - TEXT-01
  - TEXT-02
  - TEXT-03
  - TEXT-04
  - tests/unit/test_text.py
---

# A text is a 2D shape, with the same letters in every program

**Problem.** Letters come from a font. SolidCraft and MitCAD each have another one inside, and what
else is there differs for every computer. So the same model could get other letters without a word.

**What the author writes.** A text is drawn like a rectangle, and becomes a solid in the same way.

```python
with Sketch(plate.top) as label:
    Text("CBF 8", height=10)

raised = plate + label.extrude(1)
engraved = plate - label.extrude(-1)
```

- `height` is that of a capital, because you can measure that on a part.
- The middle is at the origin, as for every 2D shape: halfway the width of the line, and halfway the
  height of a capital. A letter such as g goes below that, and does not move the text up.
- The width counts the space that the font keeps beside a letter. So text of two lengths lines up
  with `align=Align.LEFT` as it does in print.

**Without a font** the letters are those of Liberation Sans. SolidCraft has that font inside. MitCAD
does not, so CBF has the outlines of 580 letters and signs and gives them to MitCAD. The model then
needs nothing on the computer.

**With a font** the program finds the letters itself. CBF gives both the name of the family, and
`bold`, because MitCAD does not know a full name such as "DejaVu Sans Bold". MitCAD takes another
font when it cannot find this one. CBF asks which font it used, and refuses the model then.

**A sketch of its own.** A program finds the areas between lines, and the hole in an O is one of
them. When something crosses the letter, that goes wrong in SolidCraft. So `backends/plan/drawing.py`
gives every text a sketch of its own, and joins the solids. A pattern of a text is drawn as one text
for every place, because SolidCraft fills the holes of copied letters and MitCAD does not copy a text.

**What is refused**

| | Why | What to do |
| --- | --- | --- |
| `loft` | a loft needs one shape on each sketch | extrude the text |
| `mirror` on the sketch | SolidCraft fills the holes of the letters | extrude first, and mirror the solid |
| more than one line | the programs put the lines at another distance | make a `Text` for every line |
| `bold` without a font | the font inside SolidCraft has no bold letters | name a font |
| Å Ç ç Ę ę Į ţ ų without a font | they have a part that crosses the letter, and SolidCraft leaves out where the two cross | name a font, and look at the letter |

**Limits.** These differ between the programs, and CBF does not see it:

- In a font that you name, letters with a crossing part can be wrong in SolidCraft. So can letters that
  touch each other, as in handwriting.
- When the font does not have a character, SolidCraft refuses it. MitCAD draws another sign and does not
  tell.
- When the font has no bold letters, SolidCraft refuses `bold`. MitCAD makes the letters thicker itself.
- In some serif fonts SolidCraft makes the letters up to 2% higher, because the programs do not
  measure the same capital. Most fonts are equal.

- `draft` on the walls of a text works for straight letters, such as H. Round ones, such as O and 8, can be
  refused, and SolidCraft can take minutes for them.

**Not there yet.** Italic letters, because the programs do not choose the same ones, extra space
between letters, and a text along a curve. Both programs can do the last two.

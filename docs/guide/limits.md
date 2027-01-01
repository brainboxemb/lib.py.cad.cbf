# What CBF cannot do

Look here before you start a model, or write a CBPF model again for CBF. Every line has an issue: say there that you
need it, because that decides what comes first. A closed issue is a limit that
stays. *Both* means in SolidCraft and in MitCAD.

## Mistakes that are known

| What goes wrong | Where | What you can do now | Issue |
| --- | --- | --- | --- |
| `arc_to` with `radius=` is refused when its end follows a parameter | SolidCraft | leave out the round corner, or use a number | [#59](https://github.com/brainboxemb/lib.py.cad.cbf/issues/59) |
| Another size in the CAD program that makes a solid fall apart, while a step such as a join follows: the solid is wrong without a message | SolidCraft | build the model again with that size | [#115](https://github.com/brainboxemb/lib.py.cad.cbf/issues/115) |
| A hole in the floor of a pocket that was cut, as in `hole(pocket.bottom, d=3)`, is refused | MitCAD | drill in the outer face first, and cut the pocket after it | [#90](https://github.com/brainboxemb/lib.py.cad.cbf/issues/90) |

## The programs differ, and CBF does not see it

| What | Difference | What you can do now | Issue |
| --- | --- | --- | --- |
| A round corner in a sketch, after switching sizes to and fro | SolidCraft can turn it over, MitCAD is right | round the corners on the solid, and not in the sketch | [#58](https://github.com/brainboxemb/lib.py.cad.cbf/issues/58) |
| A character or bold letters that a font does not have | SolidCraft refuses, MitCAD draws something else | look at the text in both programs | [#63](https://github.com/brainboxemb/lib.py.cad.cbf/issues/63) |
| Walls that do not fit in a narrow part | SolidCraft refuses, MitCAD can leave it full | measure in both programs | [#67](https://github.com/brainboxemb/lib.py.cad.cbf/issues/67) |

## Not possible yet

| What | Where | What you can do now | Issue |
| --- | --- | --- | --- |
| Let the number of loose copies of a solid follow a parameter, or put a fillet on copies of which the number follows | both | cut away or join the copies, and repeat the fillet with its step: `beveled.pattern([hole, beveled], layout)` | [#60](https://github.com/brainboxemb/lib.py.cad.cbf/issues/60) |
| Repeat or mirror a step with a shape that has a hole or a fillet of its own | MitCAD | `plate - tool.pattern(layout)` with a fixed number, or `plate - tool - tool.mirror(plane)` | [#60](https://github.com/brainboxemb/lib.py.cad.cbf/issues/60) |
| Let an angle of `rotate`, a factor for one axis, the direction of a row or the sides of a polygon follow a parameter | both | `cadmath.value(...)`, and build again after a change | [#77](https://github.com/brainboxemb/lib.py.cad.cbf/issues/77) |
| Leave out places, or repeat a pattern, on a sketch; more than 500 copies there | both | make a solid, and repeat that | [#76](https://github.com/brainboxemb/lib.py.cad.cbf/issues/76) |
| Cut only the image of a text through everything | MitCAD | give the text a depth | [#64](https://github.com/brainboxemb/lib.py.cad.cbf/issues/64) |
| Mirror a text on a sketch, space its letters, or write along a curve | both | extrude first, and mirror the solid | [#64](https://github.com/brainboxemb/lib.py.cad.cbf/issues/64) |
| A slot along an arc | both | an outline with arcs | [#69](https://github.com/brainboxemb/lib.py.cad.cbf/issues/69) |
| A loft to a point, or along more than two sketches | both | more lofts of two sketches | [#71](https://github.com/brainboxemb/lib.py.cad.cbf/issues/71) |
| Tilt faces from a plane that is not a face | both | | [#70](https://github.com/brainboxemb/lib.py.cad.cbf/issues/70) |
| Walls outside, or one wall of another thickness | both | make the solid larger first | [#66](https://github.com/brainboxemb/lib.py.cad.cbf/issues/66) |
| The inside faces of a hollow solid that is made of more solids | both | | [#65](https://github.com/brainboxemb/lib.py.cad.cbf/issues/65) |
| Scale about another point | both | move the solid afterwards | [#68](https://github.com/brainboxemb/lib.py.cad.cbf/issues/68) |
| Choose the edges of a fillet, or all edges at once | both | choose edges by their faces, before the fillet | [#78](https://github.com/brainboxemb/lib.py.cad.cbf/issues/78) |
| The head of a screw by its name, such as M6 | both | give the sizes | [#74](https://github.com/brainboxemb/lib.py.cad.cbf/issues/74) |
| A thread shorter than its hole, left-hand, or in inches | both | | [#75](https://github.com/brainboxemb/lib.py.cad.cbf/issues/75) |
| Cut with a component, repeat or mirror one, choose its faces, or joints | both | work on the solid in the block | [#72](https://github.com/brainboxemb/lib.py.cad.cbf/issues/72) |
| Gloss, transparency, the color of one face, or strength | both | set it in the CAD program | [#73](https://github.com/brainboxemb/lib.py.cad.cbf/issues/73) |

What CBF refuses because it would be a mistake in the model is not here. The message says what to do then.

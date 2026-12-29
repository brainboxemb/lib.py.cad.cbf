# Index of the probes

A probe asks a running CAD program how it behaves. There are 39. The last column says where the
choice that followed is written down; for 7 of them it is not.

The texts come from the header of each probe.

## Clear

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-CLEAR-01](../../probes/clear_design_solidcraft.py) | SolidCraft 0.76.0 | Is anything of an earlier model left after we start an empty design? | No. The measurements, the picture and the saved design are the same as in a new session, byte for byte. | **not written down yet** |
| [PROBE-CLEAR-02](../../probes/clear_design_mitcad.py) | MitCAD 0.98.0 | Is anything of an earlier model left after we start an empty design? | No. The measurements, the picture and the saved design are the same as in a new session, byte for byte. | **not written down yet** |

## Combine

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-COMBINE-01](../../probes/combine_solidcraft.py) | SolidCraft 0.76.0 | How many bodies does a combine give, and how does it read several tools? | A join with touching=one_body always gives one body. An intersection keeps what the target shares with any of the tools, not with all of them, and can fall apart. | [combining](../architecture/combining.md) |
| [PROBE-COMBINE-02](../../probes/combine_mitcad.py) | MitCAD 0.98.0 | How many bodies does a combine give, and how does it read several tools? | A join with one_body always gives one body. An intersection keeps what the target shares with any of the tools, not with all of them. Pieces of an intersection stay one body, where SolidCraft makes two. | [combining](../architecture/combining.md), [pieces](../architecture/pieces.md) |

## Cone

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-CONE-01](../../probes/cone_equal_ends_mitcad.py) | MitCAD 0.98.0 | Does MitCAD accept a cone with a top as wide as its bottom? | No, it asks for a cylinder. A wider or narrower top is fine. | **not written down yet** |

## Cut

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-CUT-01](../../probes/cut_after_split_solidcraft.py) | SolidCraft 0.76.0 | Does a second cut still find every piece? | No. The name of the body stays with one piece, so a second cut misses the other piece without an error. One solid.combine with both tools is right. | [cutting](../architecture/cutting.md) |
| [PROBE-CUT-02](../../probes/cut_that_misses_mitcad.py) | MitCAD 0.98.0 | What happens when a cut does not touch the shape? | A box that cuts directly fails when it misses. A separate combine accepts it and leaves the shape as it was. | [cutting](../architecture/cutting.md) |

## Edge

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-EDGE-01](../../probes/edge_names_solidcraft.py) | SolidCraft 0.76.0 | Does an edge name keep pointing at the same edge? | After a size change it does. After swapping two holes it does not: the names stay the same, but the name of one hole now points at the other hole. A name holds the number of the feature, not its meaning. | [edges](../architecture/edges.md) |
| [PROBE-EDGE-02](../../probes/edge_makers_solidcraft.py) | SolidCraft 0.76.0 | Does an edge still tell which shapes made its faces after they are combined? | Yes. A face keeps the number of the shape that made it, also after a cut, and when a slot splits it. Only two flush faces that become one keep one of the two names. | [edges](../architecture/edges.md) |
| [PROBE-EDGE-03](../../probes/edge_makers_mitcad.py) | MitCAD 0.98.0 | Does an edge still tell which shapes made its faces after they are combined? | Yes. A face keeps the number of the shape that made it, also after a cut, and when a slot splits it. Two flush faces that become one keep both names. | [edges](../architecture/edges.md) |
| [PROBE-EDGE-04](../../probes/merged_faces_solidcraft.py) | SolidCraft 0.76.0 | Can we find a face again when it became one with a flush face? | Yes, with a point. The new face has only the name of the first shape. SolidCraft gives a point on every face before the shapes are combined, and afterwards it tells which face is at that point. A face that is gone has its point in the material or in the air. | [edges](../architecture/edges.md) |

## Fillet

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-FILLET-01](../../probes/fillet_solidcraft.py) | SolidCraft 0.76.0 | What does a fillet do with a smooth chain and with a radius that is too large? | It can follow a smooth chain or round only the picked edge. An edge keeps its name after another fillet. A radius that is too large is refused. | [edges](../architecture/edges.md) |
| [PROBE-FILLET-02](../../probes/fillet_mitcad.py) | MitCAD 0.98.0 | What does a fillet do with a smooth chain and with a radius that is too large? | It always follows a smooth chain, and it can list those chains beforehand. An edge keeps its name after another fillet. A radius of 50 is refused, but around a whole top it can make a wrong solid of a radius that is larger than the plate is thick. | [edges](../architecture/edges.md) |

## Open

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-OPEN-01](../../probes/open_session_solidcraft.py) | SolidCraft 0.76.0 | How do we see that a design holds nothing yet, and does a design in inches change the sizes? | A new design has no path, is not dirty and has nothing to redo. Every other design has at least one of these. A design in inches reads our sizes as inches, until the design is set to millimeters. | **not written down yet** |
| [PROBE-OPEN-02](../../probes/open_session_mitcad.py) | MitCAD 0.98.0 | How do we see that a design holds nothing yet? | A new design has no path, is not modified and has nothing to redo. Every other design has at least one of these. An open window gives the same answers, and also says which design is active. | **not written down yet** |

## Outline

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-OUTLINE-01](../../probes/outline_solidcraft.py) | SolidCraft 0.76.0 | Can the program calculate an arc through a point and a round corner, and does a line keep its id? | Yes. A curve can get an id of our own, and keeps it when its corner becomes round. A corner is chosen with the two curves beside it, so not when both meet at two corners. | [sketches](../architecture/sketches.md) |
| [PROBE-OUTLINE-02](../../probes/outline_mitcad.py) | MitCAD 0.98.0 | Can the program calculate an arc through a point and a round corner, and does a line keep its id? | Yes. It chooses the ids of new curves itself, and tells them in its answer. A line keeps its id when its corner becomes round. Curves are joined when they use the same point, and a corner is chosen with that point. | [sketches](../architecture/sketches.md) |

## Pattern

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py) | SolidCraft 0.76.0 | Can one cut use a pattern of bodies, with names that we can read? | Yes. One cut with the first body and all copies is right, also when it splits the solid or when a copy misses. A copy keeps the name of the face, with the pattern and a number behind it. A pattern of a pattern adds one more. In a grid the second direction counts first. Copies can be left out by that number, but not the first body. A copy that is left out still uses one of the names that we give. | [design of patterns](patterns.md), [patterns](../architecture/patterns.md) |
| [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) | MitCAD 0.98.0 | Can one cut use a pattern of bodies, with names that we can read? | Yes. One cut with the first body and all copies is right, also when it splits the solid or when a copy misses. The name of a copied face holds the name of the first one, as in F3:inst1(F2:side0). A pattern of a pattern puts one more around it. In a grid the first direction counts first. Copies can be left out by that number, but not the first body, and the others keep theirs, also in the number of the body. | [design of patterns](patterns.md), [patterns](../architecture/patterns.md) |
| [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py) | SolidCraft 0.76.0 | Can we tell which curve on a sketch is a copy of which one? | Yes. The copies come in the order in which the first curves were drawn, again for every place, also when we give the curves in another order. A round corner is copied too. With more than 20 new curves the answer only counts them, but sketch.inspect lists all curves, the new ones last. Copies can be repeated again. The pattern command cannot leave out a place. Deleting a copy takes the pattern apart, but a copy that becomes a construction line makes no solid and leaves the pattern whole. It repeats up to 500 times. | [design of patterns](patterns.md), [patterns](../architecture/patterns.md) |
| [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) | MitCAD 0.98.0 | Can we tell which curve on a sketch is a copy of which one? | Yes. The answer names the new curves in the order in which the first ones were drawn, again for every place. A round corner is copied too. Copies cannot be repeated again: MitCAD refuses a pattern of a pattern on a sketch. In a grid the second direction counts first. A copy can be removed, and the pattern then remembers that place. More than 500 copies are fine. | [design of patterns](patterns.md), [patterns](../architecture/patterns.md) |

## Pieces

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-PIECES-01](../../probes/cut_loose_pieces_solidcraft.py) | SolidCraft 0.76.0 | Does a cut make separate bodies of pieces that were already loose? | Only when the cut splits something. Then every loose piece becomes a body; otherwise the bars stay one body. | [pieces](../architecture/pieces.md) |
| [PROBE-PIECES-02](../../probes/cut_loose_pieces_mitcad.py) | MitCAD 0.98.0 | Does a cut make separate bodies of pieces that were already loose? | Always. Every loose piece becomes a body, also when the cut splits nothing. | [pieces](../architecture/pieces.md) |

## Place

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py) | SolidCraft 0.76.0 | Can one command create a cylinder in any direction and cut with it? | Yes. solid.cylinder takes a base point and any direction as axis, and cuts at once. The result equals create, move twice and combine. | [planning](../architecture/planning.md) |
| [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) | MitCAD 0.98.0 | Can one command create a shape in any direction and cut with it? | Yes, for a box as well as a cylinder. The plane of a shape takes an origin and any direction. We may choose the id of a feature, and its body is then always <id>.b0. | [planning](../architecture/planning.md) |

## Shell

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-SHELL-01](../../probes/hollow_box_solidcraft.py) | SolidCraft 0.76.0 | Can the rim of a hollow box be chosen with the top and the sides of the box? | Yes. The strip that is left at the open top keeps the name of the top. The faces inside get a name of their own, so the outer and the inner rim stay apart. A round corner is named after the two sides that it joins. | [edges](../architecture/edges.md) |
| [PROBE-SHELL-02](../../probes/hollow_box_mitcad.py) | MitCAD 0.98.0 | Can the rim of a hollow box be chosen with the top and the sides of the box? | Yes. The strip that is left at the open top is named after the top. The faces inside get a name of their own, so the outer and the inner rim stay apart. A round corner is named after the two sides that it joins. | [edges](../architecture/edges.md) |

## Sketch

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-SKETCH-01](../../probes/sketch_faces_solidcraft.py) | SolidCraft 0.76.0 | Does a face of an extrude or a revolve tell which line of the sketch made it? | Yes. The name of the face holds the id that SolidCraft gave the line when it was drawn, for an extrude and for a revolve. The ends of an extrude are start and top. | [edges](../architecture/edges.md), [sketches](../architecture/sketches.md) |
| [PROBE-SKETCH-02](../../probes/sketch_faces_mitcad.py) | MitCAD 0.98.0 | Does a face of an extrude or a revolve tell which line of the sketch made it? | Yes. The name of the face starts with the id that we gave the line in the sketch, for an extrude and for a revolve. The ids of the lines beside it follow between brackets. The ends of an extrude are start and end. | [edges](../architecture/edges.md), [sketches](../architecture/sketches.md) |
| [PROBE-SKETCH-03](../../probes/crossing_shapes_solidcraft.py) | SolidCraft 0.76.0 | What does an extrude make of shapes in one sketch that cross or are apart? | One body. Shapes that cross become one solid without walls inside. Shapes that are apart stay one body with the setting one_body. | [sketches](../architecture/sketches.md) |
| [PROBE-SKETCH-04](../../probes/crossing_shapes_mitcad.py) | MitCAD 0.98.0 | What does an extrude make of shapes in one sketch that cross or are apart? | Shapes that cross become one solid without walls inside. Shapes that are apart become a body each, so they need a combine to stay one body. | [sketches](../architecture/sketches.md) |

## Smooth

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-SMOOTH-01](../../probes/smooth_edges_solidcraft.py) | SolidCraft 0.76.0 | Can the program tell where two faces run on into each other? | Yes. It can select the edges where the faces meet at an angle, and tell what is selected. The two edges beside a round corner are not in it. | [edges](../architecture/edges.md) |
| [PROBE-SMOOTH-02](../../probes/smooth_edges_mitcad.py) | MitCAD 0.98.0 | Can the program tell where two faces run on into each other? | Yes. The query edge_continuity gives a class for every edge: g0 where the faces meet at an angle, g1 or g2 where they run on. A seam, where a round face meets itself, is g2. | [edges](../architecture/edges.md) |

## Split

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-SPLIT-01](../../probes/use_after_split_solidcraft.py) | SolidCraft 0.76.0 | Does the next operation work on both pieces, and does joining them help? | No. The program gives no error, but the operation uses only the piece that kept the name; the other piece stays as it was. After a join of both pieces to one body, every operation gives the right volume. | [combining](../architecture/combining.md) |
| [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) | MitCAD 0.98.0 | Does the next operation work on both pieces, and does joining them help? | No. The program gives no error, but the operation uses only the piece that kept the name; the other piece stays as it was. After a join of both pieces to one body, every operation gives the right volume. | [combining](../architecture/combining.md) |
| [PROBE-SPLIT-03](../../probes/split_side_solidcraft.py) | SolidCraft 0.76.0 | Can the split command keep one side of any body and any plane? | Not always. It works for a side that is one piece. It refuses a side of two pieces, and a plane that misses the body. | [splitting](../architecture/splitting.md) |
| [PROBE-SPLIT-04](../../probes/split_side_mitcad.py) | MitCAD 0.98.0 | Can the split command keep one side of any body and any plane? | Not always. It works for a side of one or more pieces. It refuses a plane that misses the body, also for the side that has all the material. | [splitting](../architecture/splitting.md) |

## Units

| Probe | Program | Question | Answer | Choice |
| --- | --- | --- | --- | --- |
| [PROBE-UNITS-01](../../probes/units_solidcraft.py) | SolidCraft 0.76.0 | Does a design keep its size when it gets another unit afterwards? | Yes. The volume stays the same, and a new design is in millimeters again. | **not written down yet** |
| [PROBE-UNITS-02](../../probes/units_mitcad.py) | MitCAD 0.98.0 | Does a design keep its size when it gets another unit afterwards? | Yes. The volume stays the same. A size that is sent to a design in inches is still read as millimeters. | **not written down yet** |

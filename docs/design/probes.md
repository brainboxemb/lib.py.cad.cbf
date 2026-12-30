# Index of the probes

A probe asks a running CAD program how it behaves. There are 71.
This page is made from the probes and the choices. Do not change it by hand.

## Clear

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-CLEAR-01](../../probes/clear_design_solidcraft.py) | SolidCraft 0.77.0 | Is anything of an earlier model left after we start an empty design? | No. The measurements, the picture and the saved design are the same as in a new session, byte for byte. | [DESIGN-FORGE-02](forge.md#design-forge-02-building-again) |
| [PROBE-CLEAR-02](../../probes/clear_design_mitcad.py) | MitCAD 0.98.0 | Is anything of an earlier model left after we start an empty design? | No. The measurements, the picture and the saved design are the same as in a new session, byte for byte. | [DESIGN-FORGE-02](forge.md#design-forge-02-building-again) |

## Combine

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-COMBINE-01](../../probes/combine_solidcraft.py) | SolidCraft 0.77.0 | How many bodies does a combine give, and how does it read several tools? | A join with touching=one_body always gives one body. An intersection keeps what the target shares with any of the tools, not with all of them, and can fall apart. | [DESIGN-COMBINE-03](combining.md#design-combine-03-a-join-is-one-body)<br>[DESIGN-COMBINE-04](combining.md#design-combine-04-more-than-one-intersection)<br>[DESIGN-COMBINE-06](combining.md#design-combine-06-a-warning-for-loose-pieces) |
| [PROBE-COMBINE-02](../../probes/combine_mitcad.py) | MitCAD 0.98.0 | How many bodies does a combine give, and how does it read several tools? | A join with one_body always gives one body. An intersection keeps what the target shares with any of the tools, not with all of them. Pieces of an intersection stay one body, where SolidCraft makes two. | [DESIGN-COMBINE-03](combining.md#design-combine-03-a-join-is-one-body)<br>[DESIGN-COMBINE-04](combining.md#design-combine-04-more-than-one-intersection)<br>[DESIGN-COMBINE-06](combining.md#design-combine-06-a-warning-for-loose-pieces) |

## Component

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-COMPONENT-01](../../probes/component_solidcraft.py) | SolidCraft 0.77.0 | Can one part have more places, and what happens when we change one of them? | Yes. A change in the component shows at every place. A cut at one place from the outside makes a separate part of that place, and a fillet changes every place. A component as the tool of a cut stays. Two components can have the same name, and root is the design itself. | [DESIGN-COMPONENT-01](components.md#design-component-01-a-component-is-one-of-the-program)<br>[DESIGN-COMPONENT-02](components.md#design-component-02-one-part-and-more-places)<br>[DESIGN-COMPONENT-03](components.md#design-component-03-the-name-of-a-component)<br>[DESIGN-COMPONENT-04](components.md#design-component-04-changing-a-component-from-the-outside) |
| [PROBE-COMPONENT-02](../../probes/component_mitcad.py) | MitCAD 0.98.0 | Can one part have more places, and what happens when we change one of them? | Yes. A change in the component shows at every place, and "instances" measures all of them. A change from the outside is refused. A component as the tool of a cut stays. A new design has an empty Component1. A second component cannot have the same name, Root is taken by the design, and C0 is read as the id of the design. | [DESIGN-COMPONENT-01](components.md#design-component-01-a-component-is-one-of-the-program)<br>[DESIGN-COMPONENT-02](components.md#design-component-02-one-part-and-more-places)<br>[DESIGN-COMPONENT-03](components.md#design-component-03-the-name-of-a-component)<br>[DESIGN-COMPONENT-04](components.md#design-component-04-changing-a-component-from-the-outside) |

## Cone

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-CONE-01](../../probes/cone_equal_ends_mitcad.py) | MitCAD 0.98.0 | Does MitCAD accept a cone with a top as wide as its bottom? | No, it asks for a cylinder, also when the ends differ by less than a rounding shows. A wider or narrower top is fine. | [DESIGN-SOLID-03](solids.md#design-solid-03-a-cone-that-is-as-wide-at-the-top-as-at-the-bottom) |

## Cut

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-CUT-01](../../probes/cut_after_split_solidcraft.py) | SolidCraft 0.77.0 | Does a second cut still find every piece? | No. The name of the body stays with one piece, so a second cut misses the other piece without an error. One solid.combine with both tools is right. | [DESIGN-COMBINE-01](combining.md#design-combine-01-everything-is-cut-at-once) |
| [PROBE-CUT-02](../../probes/cut_that_misses_mitcad.py) | MitCAD 0.98.0 | What happens when a cut does not touch the shape? | A box that cuts directly fails when it misses. A separate combine accepts it and leaves the shape as it was. | [DESIGN-COMBINE-02](combining.md#design-combine-02-a-cut-that-misses) |

## Draft

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-DRAFT-01](../../probes/draft_solidcraft.py) | SolidCraft 0.77.0 | How does SolidCraft tilt faces, and what if a round edge is beside them? | One command does it. A positive angle takes material away on the side where the normal of the plane points to, and a negative one adds. A face keeps its name. Flat faces may tilt without the round edges beside them, and a rounded rim follows. An angle of 0 or one without room is refused, and so is the top itself. | [DESIGN-DRAFT-01](draft.md#design-draft-01-a-draft-is-a-command-of-its-own)<br>[DESIGN-DRAFT-02](draft.md#design-draft-02-the-sign-of-the-angle)<br>[DESIGN-DRAFT-03](draft.md#design-draft-03-a-round-edge-beside-a-tilted-face)<br>[DESIGN-DRAFT-04](draft.md#design-draft-04-the-face-that-keeps-its-size) |
| [PROBE-DRAFT-02](../../probes/draft_mitcad.py) | MitCAD 0.98.0 | How does MitCAD tilt faces, and what if a round edge is beside them? | One feature does it. A positive angle takes material away on the side where the normal of the plane points to, and a negative one adds. A face keeps its name. Flat faces beside round corners are refused when the corners do not tilt along. A rounded rim above the sides is left out of the solid without an error. An angle of 0 or one without room is refused, and so is the top itself. | [DESIGN-DRAFT-01](draft.md#design-draft-01-a-draft-is-a-command-of-its-own)<br>[DESIGN-DRAFT-02](draft.md#design-draft-02-the-sign-of-the-angle)<br>[DESIGN-DRAFT-03](draft.md#design-draft-03-a-round-edge-beside-a-tilted-face)<br>[DESIGN-DRAFT-04](draft.md#design-draft-04-the-face-that-keeps-its-size) |

## Edge

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-EDGE-01](../../probes/edge_names_solidcraft.py) | SolidCraft 0.77.0 | Does an edge name keep pointing at the same edge? | After a size change it does. After swapping two holes it does not: the names stay the same, but the name of one hole now points at the other hole. A name holds the number of the feature, not its meaning. | [DESIGN-EDGE-01](edges.md#design-edge-01-an-edge-is-chosen-by-the-faces-beside-it)<br>[DESIGN-EDGE-07](edges.md#design-edge-07-the-faces-of-the-shape-that-you-work-on) |
| [PROBE-EDGE-02](../../probes/edge_makers_solidcraft.py) | SolidCraft 0.77.0 | Does an edge still tell which shapes made its faces after they are combined? | Yes. A face keeps the number of the shape that made it, also after a cut, and when a slot splits it. Only two flush faces that become one keep one of the two names. | [DESIGN-EDGE-01](edges.md#design-edge-01-an-edge-is-chosen-by-the-faces-beside-it) |
| [PROBE-EDGE-03](../../probes/edge_makers_mitcad.py) | MitCAD 0.98.0 | Does an edge still tell which shapes made its faces after they are combined? | Yes. A face keeps the number of the shape that made it, also after a cut, and when a slot splits it. Two flush faces that become one keep both names. | [DESIGN-EDGE-01](edges.md#design-edge-01-an-edge-is-chosen-by-the-faces-beside-it)<br>[DESIGN-EDGE-02](edges.md#design-edge-02-two-flush-faces-that-became-one)<br>[DESIGN-EDGE-07](edges.md#design-edge-07-the-faces-of-the-shape-that-you-work-on) |
| [PROBE-EDGE-04](../../probes/merged_faces_solidcraft.py) | SolidCraft 0.77.0 | Can we find a face again when it became one with a flush face? | Yes, with a point. The new face has only the name of the first shape. SolidCraft gives a point on every face before the shapes are combined, and afterwards it tells which face is at that point. A face that is gone has its point in the material or in the air. | [DESIGN-EDGE-02](edges.md#design-edge-02-two-flush-faces-that-became-one) |

## Fillet

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-FILLET-01](../../probes/fillet_solidcraft.py) | SolidCraft 0.77.0 | What does a fillet do with a smooth chain and with a radius that is too large? | It can follow a smooth chain or round only the picked edge. An edge keeps its name after another fillet. A radius that is too large is refused. | [DESIGN-EDGE-03](edges.md#design-edge-03-going-on-along-a-smooth-chain)<br>[DESIGN-EDGE-05](edges.md#design-edge-05-a-radius-that-does-not-fit) |
| [PROBE-FILLET-02](../../probes/fillet_mitcad.py) | MitCAD 0.98.0 | What does a fillet do with a smooth chain and with a radius that is too large? | It always follows a smooth chain, and it can list those chains beforehand. An edge keeps its name after another fillet. A radius of 50 is refused, but around a whole top it can make a wrong solid of a radius that is larger than the plate is thick. | [DESIGN-EDGE-03](edges.md#design-edge-03-going-on-along-a-smooth-chain)<br>[DESIGN-EDGE-05](edges.md#design-edge-05-a-radius-that-does-not-fit) |
| [PROBE-FILLET-03](../../probes/fillet_size_mitcad.py) | MitCAD 0.98.0 | Does a right fillet ever make a solid longer, wider or higher in MitCAD? | No, not at outside edges and not in inside corners, also with a large radius and on a turned solid. So a solid that did become larger is wrong. | [DESIGN-EDGE-05](edges.md#design-edge-05-a-radius-that-does-not-fit) |

## Hole

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-HOLE-01](../../probes/hole_solidcraft.py) | SolidCraft 0.77.0 | Which holes does SolidCraft make itself, and what do they need for a place? | All of them, in one command. A place is a point on a face; several places need a sketch with points. A hole beside the face is refused. A blind hole is flat unless its type is drilled; then the angle is free. A thread gets the drill of the standard, 5 mm for M6, and accepts 4.918 mm. Other bodies in the way are drilled too, unless we name the body. It knows the sizes for screws, but its counterbore for M6 is 0.1 mm deeper than that of MitCAD. | [DESIGN-HOLE-01](holes.md#design-hole-01-a-hole-is-a-command-of-its-own)<br>[DESIGN-HOLE-03](holes.md#design-hole-03-room-for-the-head-of-a-screw)<br>[DESIGN-HOLE-04](holes.md#design-hole-04-the-bottom-of-a-hole)<br>[DESIGN-HOLE-05](holes.md#design-hole-05-which-bodies-are-drilled)<br>[DESIGN-HOLE-06](holes.md#design-hole-06-the-bore-of-a-thread) |
| [PROBE-HOLE-02](../../probes/hole_mitcad.py) | MitCAD 0.98.0 | Which holes does MitCAD make itself, and what do they need for a place? | All of them, in one command, also with several places at once. It needs a face and points on it; a hole beside the face is refused. A blind hole gets a point of 118 degrees, or of another angle, unless it is flat. A thread sets the bore to its smallest diameter, 4.917 mm for M6, and ignores the diameter that we give. Other bodies in the way are drilled too, unless we name the body. It has a table of sizes for screws. | [DESIGN-HOLE-01](holes.md#design-hole-01-a-hole-is-a-command-of-its-own)<br>[DESIGN-HOLE-03](holes.md#design-hole-03-room-for-the-head-of-a-screw)<br>[DESIGN-HOLE-04](holes.md#design-hole-04-the-bottom-of-a-hole)<br>[DESIGN-HOLE-05](holes.md#design-hole-05-which-bodies-are-drilled)<br>[DESIGN-HOLE-06](holes.md#design-hole-06-the-bore-of-a-thread) |
| [PROBE-HOLE-03](../../probes/hole_place_solidcraft.py) | SolidCraft 0.77.0 | What does SolidCraft do with a hole when its point is beside the face? | It gives only a warning when nothing is hit. Above a groove it drills on, and measures the depth from the bottom of that groove. inspect.classify_points tells before the hole whether a point is on the body. A hole that goes through does not touch what is above the sketch, and a wide one leaves two bodies. | [DESIGN-HOLE-02](holes.md#design-hole-02-where-a-hole-starts)<br>[DESIGN-HOLE-05](holes.md#design-hole-05-which-bodies-are-drilled) |
| [PROBE-HOLE-04](../../probes/hole_place_mitcad.py) | MitCAD 0.98.0 | What does MitCAD do with a hole when its point is beside the face? | It is refused only when no hole of the feature hits anything. Above a groove it drills on, and measures the depth from the sketch. The distance between a point of the sketch and the face tells it before the hole, also when the face was split and we give its old name. A wide hole leaves two bodies. | [DESIGN-HOLE-02](holes.md#design-hole-02-where-a-hole-starts)<br>[DESIGN-HOLE-05](holes.md#design-hole-05-which-bodies-are-drilled) |

## Loft

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-LOFT-01](../../probes/loft_solidcraft.py) | SolidCraft 0.77.0 | What solid does SolidCraft make between sketches, and how is each face called? | One command does it. Between two rectangles or two circles the volume is as calculated. Two sketches in one plane are refused, and so are two loose shapes on each sketch. With a third sketch it makes a smooth wall through all of them. The ends are called start and end, and a wall has the name of the curve on the first sketch. | [DESIGN-LOFT-01](loft.md#design-loft-01-a-loft-is-a-command-of-its-own)<br>[DESIGN-LOFT-02](loft.md#design-loft-02-round-corners)<br>[DESIGN-LOFT-03](loft.md#design-loft-03-how-many-sketches)<br>[DESIGN-LOFT-04](loft.md#design-loft-04-where-the-sketches-are) |
| [PROBE-LOFT-02](../../probes/loft_mitcad.py) | MitCAD 0.98.0 | What solid does MitCAD make between sketches, and how is each face called? | One feature does it. Between two rectangles or two circles the volume is as calculated. Round corners only come out right with tangent_edges=keep; otherwise lines and arcs become one wall, which is another solid. Two sketches in one plane give a body without volume and no error. The ends are called start and end, and a wall has the name of the curve on the first sketch. | [DESIGN-LOFT-01](loft.md#design-loft-01-a-loft-is-a-command-of-its-own)<br>[DESIGN-LOFT-02](loft.md#design-loft-02-round-corners)<br>[DESIGN-LOFT-04](loft.md#design-loft-04-where-the-sketches-are)<br>[DESIGN-SOLID-05](solids.md#design-solid-05-a-box-with-another-size-at-the-top) |

## Material

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-MATERIAL-01](../../probes/material_solidcraft.py) | SolidCraft 0.77.0 | What gets the color and the material of a component, and which names are free? | A component gives its color to its own bodies, and not to those of a component in it. It reads a name that is a number as the number of a component. A material goes to bodies, and every place has it. A name can be used once, in capitals or not, and the materials of SolidCraft itself take theirs. Without a material, a body has Default. A material can have a color, and that of the component goes before it. A STEP file has the colors that you see. | [DESIGN-COMPONENT-05](components.md#design-component-05-the-color-of-a-component)<br>[DESIGN-COMPONENT-06](components.md#design-component-06-the-material-of-a-component) |
| [PROBE-MATERIAL-02](../../probes/material_mitcad.py) | MitCAD 0.98.0 | What gets the color and the material of a component, and which names are free? | A component has a material, and one in it does not get that. A color goes to one body. A name can be used once, also one of MitCAD itself, for a material and for a color. PETG and petg are two names. A STEP file does not have the colors. | [DESIGN-COMPONENT-05](components.md#design-component-05-the-color-of-a-component)<br>[DESIGN-COMPONENT-06](components.md#design-component-06-the-material-of-a-component) |

## Mirror

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-MIRROR-01](../../probes/mirror_solidcraft.py) | SolidCraft 0.77.0 | Does a mirror give a second body, about any plane, with readable names? | Yes, about an origin plane or any plane with a point and a direction. The image is a body of its own, also when it overlaps the first one, and it stays when the first one is removed. A face of it keeps its name, with the mirror behind it, as in F1:+z@F2.1, the same as in a pattern. | [DESIGN-MIRROR-01](mirror.md#design-mirror-01-the-program-mirrors-a-body)<br>[DESIGN-MIRROR-02](mirror.md#design-mirror-02-only-the-image-of-a-solid) |
| [PROBE-MIRROR-02](../../probes/mirror_mitcad.py) | MitCAD 0.98.0 | Does a mirror give a second body, about any plane, with readable names? | Yes, about an origin plane or any plane with a point and a direction. The image is a body of its own, also when it overlaps the first one, and it stays when the first one is removed. The name of its face holds the name of the first one, as in F2:inst1(F1:top), the same as in a pattern. | [DESIGN-MIRROR-01](mirror.md#design-mirror-01-the-program-mirrors-a-body)<br>[DESIGN-MIRROR-02](mirror.md#design-mirror-02-only-the-image-of-a-solid) |
| [PROBE-MIRROR-03](../../probes/mirror_sketch_solidcraft.py) | SolidCraft 0.77.0 | Can a sketch mirror curves about any line, also those of a pattern? | Yes. About an axis of the sketch, or about a construction line that we draw first. A mirror of a pattern works, and so does a pattern of a mirror. | [DESIGN-MIRROR-03](mirror.md#design-mirror-03-a-2d-shape-and-its-image)<br>[DESIGN-MIRROR-04](mirror.md#design-mirror-04-only-the-image-of-a-2d-shape-or-a-mirror-together-with-a-pattern) |
| [PROBE-MIRROR-04](../../probes/mirror_sketch_mitcad.py) | MitCAD 0.98.0 | Can a sketch mirror curves about any line, also those of a pattern? | Yes. About an axis of the sketch, or about a construction line that we draw first. A mirror of a pattern works, and so does a pattern of a mirror. | [DESIGN-MIRROR-03](mirror.md#design-mirror-03-a-2d-shape-and-its-image)<br>[DESIGN-MIRROR-04](mirror.md#design-mirror-04-only-the-image-of-a-2d-shape-or-a-mirror-together-with-a-pattern) |

## Open

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-OPEN-01](../../probes/open_session_solidcraft.py) | SolidCraft 0.77.0 | How do we see that a design holds nothing yet, and does a design in inches change the sizes? | A new design has no path, is not dirty and has nothing to redo. Every other design has at least one of these. A design in inches reads our sizes as inches, until the design is set to millimeters. | [DESIGN-FORGE-01](forge.md#design-forge-01-cbf-builds-only-in-an-empty-design)<br>[DESIGN-FORGE-03](forge.md#design-forge-03-sizes-go-to-the-program-in-millimeters) |
| [PROBE-OPEN-02](../../probes/open_session_mitcad.py) | MitCAD 0.98.0 | How do we see that a design holds nothing yet? | A new design has no path, is not modified and has nothing to redo. Every other design has at least one of these. An open window gives the same answers, and also says which design is active. | [DESIGN-FORGE-01](forge.md#design-forge-01-cbf-builds-only-in-an-empty-design) |

## Outline

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-OUTLINE-01](../../probes/outline_solidcraft.py) | SolidCraft 0.77.0 | Can the program calculate an arc through a point and a round corner, and does a line keep its id? | Yes. A curve can get an id of our own, and keeps it when its corner becomes round. A corner is chosen with the two curves beside it, so not when both meet at two corners. | [DESIGN-SKETCH-03](sketches.md#design-sketch-03-arcs-and-round-corners)<br>[DESIGN-SKETCH-04](sketches.md#design-sketch-04-one-round-corner-in-an-outline-of-two-segments) |
| [PROBE-OUTLINE-02](../../probes/outline_mitcad.py) | MitCAD 0.98.0 | Can the program calculate an arc through a point and a round corner, and does a line keep its id? | Yes. It chooses the ids of new curves itself, and tells them in its answer. A line keeps its id when its corner becomes round. Curves are joined when they use the same point, and a corner is chosen with that point. | [DESIGN-SKETCH-03](sketches.md#design-sketch-03-arcs-and-round-corners)<br>[DESIGN-SKETCH-04](sketches.md#design-sketch-04-one-round-corner-in-an-outline-of-two-segments) |

## Parameter

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py) | SolidCraft 0.77.0 | What can follow a parameter, and what stays where it was? | A size, a corner, a move, the factor of a scale and the number of circles on a sketch follow. The matrix of a move and the origin of a scale take only numbers. A point on a sketch that nothing holds can go along with the others, so it has to be fixed. A half is rounded up. Units and functions cannot be a name. | [DESIGN-PARAMETER-01](parameters.md#design-parameter-01-a-parameter-with-a-name-and-a-type)<br>[DESIGN-PARAMETER-02](parameters.md#design-parameter-02-where-a-formula-is-not-possible)<br>[DESIGN-PARAMETER-03](parameters.md#design-parameter-03-the-functions-of-cadmath)<br>[DESIGN-PARAMETER-04](parameters.md#design-parameter-04-a-number-of-copies-that-follows) |
| [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py) | MitCAD 0.98.0 | What can follow a parameter, and what stays where it was? | A size, a move, the factor of a scale and a construction plane at a distance follow. The origin of a plane, the matrix of a move, the point of a scale and a point on a sketch take only numbers; a dimension on the sketch follows. The number of copies follows for a pattern of features, and not on a sketch. A half is rounded up. Units and functions cannot be a name. | [DESIGN-PARAMETER-01](parameters.md#design-parameter-01-a-parameter-with-a-name-and-a-type)<br>[DESIGN-PARAMETER-02](parameters.md#design-parameter-02-where-a-formula-is-not-possible)<br>[DESIGN-PARAMETER-03](parameters.md#design-parameter-03-the-functions-of-cadmath)<br>[DESIGN-PARAMETER-04](parameters.md#design-parameter-04-a-number-of-copies-that-follows) |

## Pattern

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py) | SolidCraft 0.77.0 | Can one cut use a pattern of bodies, with names that we can read? | Yes. One cut with the first body and all copies is right, also when it splits the solid or when a copy misses. A copy keeps the name of the face, with the pattern and a number behind it. A pattern of a pattern adds one more. In a grid the second direction counts first. Copies can be left out by that number, but not the first body. A copy that is left out still uses one of the names that we give. | [DESIGN-PATTERN-01](patterns.md#design-pattern-01-a-pattern-repeats-bodies-and-one-cut-uses-them-all)<br>[DESIGN-PATTERN-02](patterns.md#design-pattern-02-skip-leaves-out-a-place)<br>[DESIGN-PATTERN-03](patterns.md#design-pattern-03-skip-with-the-first-place)<br>[DESIGN-PATTERN-04](patterns.md#design-pattern-04-skip-with-all-corners-of-a-grid) |
| [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) | MitCAD 0.98.0 | Can one cut use a pattern of bodies, with names that we can read? | Yes. One cut with the first body and all copies is right, also when it splits the solid or when a copy misses. The name of a copied face holds the name of the first one, as in F3:inst1(F2:side0). A pattern of a pattern puts one more around it. In a grid the first direction counts first. Copies can be left out by that number, but not the first body, and the others keep theirs, also in the number of the body. | [DESIGN-PATTERN-01](patterns.md#design-pattern-01-a-pattern-repeats-bodies-and-one-cut-uses-them-all)<br>[DESIGN-PATTERN-02](patterns.md#design-pattern-02-skip-leaves-out-a-place)<br>[DESIGN-PATTERN-03](patterns.md#design-pattern-03-skip-with-the-first-place)<br>[DESIGN-PATTERN-04](patterns.md#design-pattern-04-skip-with-all-corners-of-a-grid) |
| [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py) | SolidCraft 0.77.0 | Can we tell which curve on a sketch is a copy of which one? | Yes. The copies come in the order in which the first curves were drawn, again for every place, also when we give the curves in another order. A round corner is copied too. With more than 20 new curves the answer only counts them, but sketch.inspect lists all curves, the new ones last. Copies can be repeated again. The pattern command cannot leave out a place. Deleting a copy takes the pattern apart, but a copy that becomes a construction line makes no solid and leaves the pattern whole. It repeats up to 500 times. | [DESIGN-PATTERN-05](patterns.md#design-pattern-05-a-pattern-repeats-curves)<br>[DESIGN-PATTERN-06](patterns.md#design-pattern-06-skip-on-a-sketch)<br>[DESIGN-PATTERN-07](patterns.md#design-pattern-07-a-pattern-of-a-pattern-on-a-sketch)<br>[DESIGN-PATTERN-09](patterns.md#design-pattern-09-more-than-500-copies-on-a-sketch) |
| [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) | MitCAD 0.98.0 | Can we tell which curve on a sketch is a copy of which one? | Yes. The answer names the new curves in the order in which the first ones were drawn, again for every place. A round corner is copied too. Copies cannot be repeated again: MitCAD refuses a pattern of a pattern on a sketch. In a grid the second direction counts first. A copy can be removed, and the pattern then remembers that place. More than 500 copies are fine. | [DESIGN-PATTERN-05](patterns.md#design-pattern-05-a-pattern-repeats-curves)<br>[DESIGN-PATTERN-06](patterns.md#design-pattern-06-skip-on-a-sketch)<br>[DESIGN-PATTERN-07](patterns.md#design-pattern-07-a-pattern-of-a-pattern-on-a-sketch)<br>[DESIGN-PATTERN-09](patterns.md#design-pattern-09-more-than-500-copies-on-a-sketch) |

## Pieces

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-PIECES-01](../../probes/cut_loose_pieces_solidcraft.py) | SolidCraft 0.77.0 | Does a cut make separate bodies of pieces that were already loose? | Only when the cut splits something. Then every loose piece becomes a body; otherwise the bars stay one body. | [DESIGN-COMBINE-06](combining.md#design-combine-06-a-warning-for-loose-pieces) |
| [PROBE-PIECES-02](../../probes/cut_loose_pieces_mitcad.py) | MitCAD 0.98.0 | Does a cut make separate bodies of pieces that were already loose? | Always. Every loose piece becomes a body, also when the cut splits nothing. | [DESIGN-COMBINE-06](combining.md#design-combine-06-a-warning-for-loose-pieces) |

## Place

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py) | SolidCraft 0.77.0 | Can one command create a cylinder in any direction and cut with it? | Yes. solid.cylinder takes a base point and any direction as axis, and cuts at once. The result equals create, move twice and combine. | [DESIGN-SOLID-01](solids.md#design-solid-01-a-basic-solid-is-one-command-of-the-program)<br>[DESIGN-SOLID-02](solids.md#design-solid-02-a-solid-is-made-at-its-final-place) |
| [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) | MitCAD 0.98.0 | Can one command create a shape in any direction and cut with it? | Yes, for a box as well as a cylinder. The plane of a shape takes an origin and any direction. We may choose the id of a feature, and its body is then always <id>.b0. | [DESIGN-SOLID-01](solids.md#design-solid-01-a-basic-solid-is-one-command-of-the-program)<br>[DESIGN-SOLID-02](solids.md#design-solid-02-a-solid-is-made-at-its-final-place) |

## Scale

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SCALE-01](../../probes/scale_solidcraft.py) | SolidCraft 0.77.0 | What does SolidCraft scale, along which axes, and does a face keep its name? | One command does it, about any point, with one factor or one for each axis. The axes are those of the world, so a box that was turned gets slanted. A face keeps its name. A factor of 0 or less is refused. | [DESIGN-SCALE-01](scale.md#design-scale-01-the-program-scales)<br>[DESIGN-SCALE-02](scale.md#design-scale-02-the-point-that-stays)<br>[DESIGN-SCALE-03](scale.md#design-scale-03-a-factor-for-each-axis-and-a-turn) |
| [PROBE-SCALE-02](../../probes/scale_mitcad.py) | MitCAD 0.98.0 | What does MitCAD scale, along which axes, and does a face keep its name? | One feature does it, about any point, with one factor or one for each axis. The axes are those of the model, so a box that was turned gets slanted. A face keeps its name. A factor of 0 or less is refused. | [DESIGN-SCALE-01](scale.md#design-scale-01-the-program-scales)<br>[DESIGN-SCALE-02](scale.md#design-scale-02-the-point-that-stays)<br>[DESIGN-SCALE-03](scale.md#design-scale-03-a-factor-for-each-axis-and-a-turn) |

## Shape

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SHAPE-01](../../probes/sketch_shapes_solidcraft.py) | SolidCraft 0.77.0 | Which 2D shapes does SolidCraft draw with one command? | A slot between two centers, by its full length or along an arc, an ellipse, a rounded rectangle and a regular polygon, also one with an odd number of sides. A slot must be longer than it is wide, and a corner radius less than half the shorter side. | [DESIGN-SKETCH-09](sketches.md#design-sketch-09-a-slot)<br>[DESIGN-SKETCH-10](sketches.md#design-sketch-10-an-ellipse)<br>[DESIGN-SKETCH-11](sketches.md#design-sketch-11-a-regular-polygon)<br>[DESIGN-SKETCH-12](sketches.md#design-sketch-12-a-rectangle-with-round-corners) |
| [PROBE-SHAPE-02](../../probes/sketch_shapes_mitcad.py) | MitCAD 0.98.0 | Which 2D shapes does MitCAD draw with one command? | A slot between two centers or along an arc, an ellipse, a rounded rectangle and a regular polygon, also one with an odd number of sides. A slot without a length is refused. | [DESIGN-SKETCH-09](sketches.md#design-sketch-09-a-slot)<br>[DESIGN-SKETCH-10](sketches.md#design-sketch-10-an-ellipse)<br>[DESIGN-SKETCH-11](sketches.md#design-sketch-11-a-regular-polygon)<br>[DESIGN-SKETCH-12](sketches.md#design-sketch-12-a-rectangle-with-round-corners) |

## Shell

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SHELL-01](../../probes/hollow_box_solidcraft.py) | SolidCraft 0.77.0 | Can the rim of a hollow box be chosen with the top and the sides of the box? | Yes. The strip that is left at the open top keeps the name of the top. The faces inside get a name of their own, so the outer and the inner rim stay apart. A round corner is named after the two sides that it joins. | [DESIGN-EDGE-06](edges.md#design-edge-06-the-inner-rim-of-a-hollow-box)<br>[DESIGN-SHELL-03](shell.md#design-shell-03-the-faces-inside) |
| [PROBE-SHELL-02](../../probes/hollow_box_mitcad.py) | MitCAD 0.98.0 | Can the rim of a hollow box be chosen with the top and the sides of the box? | Yes. The strip that is left at the open top is named after the top. The faces inside get a name of their own, so the outer and the inner rim stay apart. A round corner is named after the two sides that it joins. | [DESIGN-EDGE-06](edges.md#design-edge-06-the-inner-rim-of-a-hollow-box)<br>[DESIGN-SHELL-03](shell.md#design-shell-03-the-faces-inside) |
| [PROBE-SHELL-03](../../probes/shell_solidcraft.py) | SolidCraft 0.77.0 | What can SolidCraft make hollow, and what if a wall does not fit? | One command does it, with one, several or no faces open, and also with walls to the outside. A hole gets a wall around it. With all sides open two bodies are left. A wall that leaves no room is refused, also when only a part of the solid has no room. A fillet that would break through the wall is refused. A chamfer of the upright edges is not: it cuts slits in the corners. | [DESIGN-SHELL-01](shell.md#design-shell-01-a-shell-is-a-command-of-its-own)<br>[DESIGN-SHELL-02](shell.md#design-shell-02-which-faces-are-open)<br>[DESIGN-SHELL-04](shell.md#design-shell-04-a-wall-that-does-not-fit)<br>[DESIGN-SHELL-05](shell.md#design-shell-05-where-the-walls-are) |
| [PROBE-SHELL-04](../../probes/shell_mitcad.py) | MitCAD 0.98.0 | What can MitCAD make hollow, and what if a wall does not fit? | One feature does it, with one, several or no faces open, and also with walls to the outside. A hole gets a wall around it. With all sides open it stays one body of two pieces. A wall that leaves no room is refused, but a part of the solid without room is left full. A fillet or a chamfer around the bottom may break through the wall without an error; the new face then has no distance to the faces inside. | [DESIGN-SHELL-01](shell.md#design-shell-01-a-shell-is-a-command-of-its-own)<br>[DESIGN-SHELL-02](shell.md#design-shell-02-which-faces-are-open)<br>[DESIGN-SHELL-04](shell.md#design-shell-04-a-wall-that-does-not-fit)<br>[DESIGN-SHELL-05](shell.md#design-shell-05-where-the-walls-are) |

## Sketch

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SKETCH-01](../../probes/sketch_faces_solidcraft.py) | SolidCraft 0.77.0 | Does a face of an extrude or a revolve tell which line of the sketch made it? | Yes. The name of the face holds the id that SolidCraft gave the line when it was drawn, for an extrude and for a revolve. The ends of an extrude are start and top. | [DESIGN-SKETCH-05](sketches.md#design-sketch-05-a-segment-gives-its-name-to-a-face) |
| [PROBE-SKETCH-02](../../probes/sketch_faces_mitcad.py) | MitCAD 0.98.0 | Does a face of an extrude or a revolve tell which line of the sketch made it? | Yes. The name of the face starts with the id that we gave the line in the sketch, for an extrude and for a revolve. The ids of the lines beside it follow between brackets. The ends of an extrude are start and end. | [DESIGN-SKETCH-05](sketches.md#design-sketch-05-a-segment-gives-its-name-to-a-face) |
| [PROBE-SKETCH-03](../../probes/crossing_shapes_solidcraft.py) | SolidCraft 0.77.0 | What does an extrude make of shapes in one sketch that cross or are apart? | One body. Shapes that cross become one solid without walls inside. Shapes that are apart stay one body with the setting one_body. | [DESIGN-SKETCH-06](sketches.md#design-sketch-06-joined-shapes-are-one-sketch) |
| [PROBE-SKETCH-04](../../probes/crossing_shapes_mitcad.py) | MitCAD 0.98.0 | What does an extrude make of shapes in one sketch that cross or are apart? | Shapes that cross become one solid without walls inside. Shapes that are apart become a body each, so they need a combine to stay one body. | [DESIGN-SKETCH-06](sketches.md#design-sketch-06-joined-shapes-are-one-sketch) |

## Smooth

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SMOOTH-01](../../probes/smooth_edges_solidcraft.py) | SolidCraft 0.77.0 | Can the program tell where two faces run on into each other? | Yes. It can select the edges where the faces meet at an angle, and tell what is selected. The two edges beside a round corner are not in it. | [DESIGN-EDGE-04](edges.md#design-edge-04-edges-where-faces-run-on-into-each-other) |
| [PROBE-SMOOTH-02](../../probes/smooth_edges_mitcad.py) | MitCAD 0.98.0 | Can the program tell where two faces run on into each other? | Yes. The query edge_continuity gives a class for every edge: g0 where the faces meet at an angle, g1 or g2 where they run on. A seam, where a round face meets itself, is g2. | [DESIGN-EDGE-04](edges.md#design-edge-04-edges-where-faces-run-on-into-each-other) |

## Split

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-SPLIT-01](../../probes/use_after_split_solidcraft.py) | SolidCraft 0.77.0 | Does the next operation work on both pieces, and does joining them help? | No. The program gives no error, but the operation uses only the piece that kept the name; the other piece stays as it was. After a join of both pieces to one body, every operation gives the right volume. | [DESIGN-COMBINE-05](combining.md#design-combine-05-going-on-after-a-solid-fell-apart) |
| [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) | MitCAD 0.98.0 | Does the next operation work on both pieces, and does joining them help? | No. The program gives no error, but the operation uses only the piece that kept the name; the other piece stays as it was. After a join of both pieces to one body, every operation gives the right volume. | [DESIGN-COMBINE-01](combining.md#design-combine-01-everything-is-cut-at-once)<br>[DESIGN-COMBINE-05](combining.md#design-combine-05-going-on-after-a-solid-fell-apart)<br>[DESIGN-THROUGH-02](through.md#design-through-02-several-cuts-in-a-row) |
| [PROBE-SPLIT-03](../../probes/split_side_solidcraft.py) | SolidCraft 0.77.0 | Can the split command keep one side of any body and any plane? | Not always. It works for a side that is one piece. It refuses a side of two pieces, and a plane that misses the body. Without a side it gives all pieces, and the largest one keeps the name of the body. | [DESIGN-SPLIT-01](split.md#design-split-01-keeping-one-side-of-a-solid)<br>[DESIGN-SPLIT-02](split.md#design-split-02-a-plane-that-misses) |
| [PROBE-SPLIT-04](../../probes/split_side_mitcad.py) | MitCAD 0.98.0 | Can the split command keep one side of any body and any plane? | Not always. It works for a side of one or more pieces. It refuses a plane that misses the body, also for the side that has all the material. | [DESIGN-SPLIT-01](split.md#design-split-01-keeping-one-side-of-a-solid)<br>[DESIGN-SPLIT-02](split.md#design-split-02-a-plane-that-misses) |

## Text

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-TEXT-01](../../probes/text_solidcraft.py) | SolidCraft 0.77.0 | Which font does SolidCraft have itself, and do the holes in letters stay open? | It has Liberation Sans inside, without bold letters, and refuses a font that is not installed. A character that the font does not have gives only a warning. The height is that of a capital, and letters are not moved closer together. The hole in an O is no material, but it is filled when we mirror or repeat the curves, or when a second letter crosses it. In a frame around an O, the hole of the O stays open. Where two parts of one letter cross, as in Å, it leaves the material out. | [DESIGN-TEXT-01](text.md#design-text-01-the-letters-without-a-font)<br>[DESIGN-TEXT-02](text.md#design-text-02-the-size-and-the-place-of-a-text)<br>[DESIGN-TEXT-03](text.md#design-text-03-the-holes-in-letters)<br>[DESIGN-TEXT-04](text.md#design-text-04-a-font-that-is-not-installed) |
| [PROBE-TEXT-02](../../probes/text_mitcad.py) | MitCAD 0.98.0 | Can MitCAD draw the same letters as SolidCraft, and which areas are the letters? | Yes. It has Droid Sans inside, not Liberation Sans, and refuses to read a font file. But it takes outlines from us, and then every letter has the size that SolidCraft gives it, when we switch off that it moves letters closer together. For a font that is not installed it takes Droid Sans, with a warning. A character that the font does not have gives no warning. The hole in a letter is an area like any other, and the answer tells that it is a hole. A pattern on a sketch does not take a text. | [DESIGN-TEXT-01](text.md#design-text-01-the-letters-without-a-font)<br>[DESIGN-TEXT-02](text.md#design-text-02-the-size-and-the-place-of-a-text)<br>[DESIGN-TEXT-03](text.md#design-text-03-the-holes-in-letters)<br>[DESIGN-TEXT-04](text.md#design-text-04-a-font-that-is-not-installed) |

## Thread

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-THREAD-01](../../probes/thread_solidcraft.py) | SolidCraft 0.77.0 | How large is a modeled thread, and where does it stop? | It drills the smallest diameter of the thread and cuts the groove in that. Above a bottom the groove stops 0.43 mm earlier for M6. A shorter thread, or one that goes through, is as long as we ask. An unknown size is refused. | [DESIGN-HOLE-07](holes.md#design-hole-07-a-modeled-thread) |
| [PROBE-THREAD-02](../../probes/thread_mitcad.py) | MitCAD 0.98.0 | How large is a modeled thread, and where does it stop? | It drills the smallest diameter of the thread and cuts the groove in that, down to the bottom. The diameter that we give does not matter. An unknown size is refused. | [DESIGN-HOLE-07](holes.md#design-hole-07-a-modeled-thread) |

## Through

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-THROUGH-01](../../probes/through_all_solidcraft.py) | SolidCraft 0.77.0 | What does an extrude through everything cut, and what when it hits nothing? | It starts at the sketch, so one direction leaves what is on the other side. A second switch adds that side. A drawing beside the body gives only a warning. With several bodies there is also a warning for each body that is missed. When it splits a body, the next cut misses the piece that got another name. | [DESIGN-THROUGH-01](through.md#design-through-01-which-way-it-goes)<br>[DESIGN-THROUGH-02](through.md#design-through-02-several-cuts-in-a-row)<br>[DESIGN-THROUGH-03](through.md#design-through-03-a-cut-that-hits-nothing) |
| [PROBE-THROUGH-02](../../probes/through_all_mitcad.py) | MitCAD 0.98.0 | What does an extrude through everything cut, and what when it hits nothing? | It starts at the sketch, so one direction leaves what is on the other side. One switch adds that side. A drawing that hits nothing is refused, and the text of the error depends on where the drawing lies. | [DESIGN-THROUGH-01](through.md#design-through-01-which-way-it-goes)<br>[DESIGN-THROUGH-03](through.md#design-through-03-a-cut-that-hits-nothing) |

## Units

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-UNITS-01](../../probes/units_solidcraft.py) | SolidCraft 0.77.0 | Does a design keep its size when it gets another unit afterwards? | Yes. The volume stays the same, and a new design is in millimeters again. | [DESIGN-FORGE-03](forge.md#design-forge-03-sizes-go-to-the-program-in-millimeters) |
| [PROBE-UNITS-02](../../probes/units_mitcad.py) | MitCAD 0.98.0 | Does a design keep its size when it gets another unit afterwards? | Yes. The volume stays the same. A size that is sent to a design in inches is still read as millimeters. | [DESIGN-FORGE-03](forge.md#design-forge-03-sizes-go-to-the-program-in-millimeters) |

## Wedge

| Probe | Program | Question | Answer | Choices |
| --- | --- | --- | --- | --- |
| [PROBE-WEDGE-01](../../probes/wedge_solidcraft.py) | SolidCraft 0.77.0 | Can a wedge be a tapered box, and can we tell its faces apart? | Yes. It narrows or widens along Y, in two directions at once, and has no option to turn it. Its faces only have numbers. The first four are always the same sides, but which of the last two is the narrow end depends on the sizes. The direction of a face tells it, and the numbers stay the same when the wedge moves. | [DESIGN-SOLID-05](solids.md#design-solid-05-a-box-with-another-size-at-the-top) |

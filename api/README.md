# The API of CBF

Every name links to its definition: parameters, units, limits and an example.
This page is made from the definitions. Do not change it by hand.

## solid/shapes

You make a solid with these.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Box`](solid/shapes/box.yml) | A box with its center at the origin. |  |
| [`Cone`](solid/shapes/cone.yml) | A cone, or a cone without its point, with its center at the origin. |  |
| [`Cylinder`](solid/shapes/cylinder.yml) | A cylinder with its center at the origin. |  |
| [`Dovetail`](solid/shapes/dovetail.yml) | A slide that holds: a rail that is wider at its top, and a groove around it. |  |
| [`Dovetail.groove`](solid/shapes/dovetail_groove.yml) | Make the groove to cut away, which goes down from the XY plane along X. |  |
| [`Dovetail.rail`](solid/shapes/dovetail_rail.yml) | Make the rail, which stands on the XY plane and runs along X. |  |
| [`Solid`](solid/shapes/solid.yml) | A 3D shape. Extend it to make a shape of your own, with sizes and build(). | [`a - b`](solid/operations/cut.yml), [`a & b`](solid/operations/intersect.yml), [`a + b`](solid/operations/join.yml), [`Solid.pattern`](solid/operations/pattern.yml), [`Solid.mirror`](solid/placement/mirror.yml) |
| [`Sphere`](solid/shapes/sphere.yml) | A sphere with its center at the origin. |  |
| [`TaperedBox`](solid/shapes/tapered_box.yml) | A box with another length and width at the top, with its center at the origin. |  |
| [`Torus`](solid/shapes/torus.yml) | A ring around Z with its center at the origin. |  |

## solid/operations

You call these on a solid.

| Name | What it is |
| --- | --- |
| [`Solid.chamfer`](solid/operations/chamfer.yml) | Cut off the chosen edges, equally far on both faces. |
| [`Solid.copy`](solid/operations/copy.yml) | Return an equal solid at the same place. |
| [`a - b`](solid/operations/cut.yml) | Remove the material of other from this solid. |
| [`Solid.draft`](solid/operations/draft.yml) | Tilt faces, further away from a flat face that keeps its size. |
| [`Solid.fillet`](solid/operations/fillet.yml) | Round the chosen edges. |
| [`Solid.hole`](solid/operations/hole.yml) | Drill one or more equal holes, square to a flat face. |
| [`a & b`](solid/operations/intersect.yml) | Keep only the material that this solid and other share. |
| [`a + b`](solid/operations/join.yml) | Join this solid and other into one solid, or add a step to this solid. |
| [`Solid.pattern`](solid/operations/pattern.yml) | Repeat steps of this solid, or with only a layout the whole solid. |
| [`Solid.scale`](solid/operations/scale.yml) | Make this solid larger or smaller, from its own origin. |
| [`Solid.shell`](solid/operations/shell.yml) | Hollow this solid, and leave walls of one thickness. |
| [`Solid.split`](solid/operations/split.yml) | Split this solid with a plane, and choose a side: positive or negative. |

## solid/operations/hole_params

You only give these to `hole`.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Counterbore`](solid/operations/hole_params/counterbore.yml) | A wider start of a hole with a flat bottom, for the head of a bolt. | [`Solid.hole`](solid/operations/hole.yml), [`Hole`](solid/steps/hole.yml) |
| [`Countersink`](solid/operations/hole_params/countersink.yml) | A cone at the start of a hole, for a screw with a flat head. | [`Solid.hole`](solid/operations/hole.yml), [`Hole`](solid/steps/hole.yml) |
| [`DrillPoint`](solid/operations/hole_params/drill_point.yml) | The point of a drill at the bottom of a hole. | [`Solid.hole`](solid/operations/hole.yml), [`Hole`](solid/steps/hole.yml) |
| [`Thread`](solid/operations/hole_params/thread.yml) | The thread in a tapped hole, in place of the diameter. | [`Solid.hole`](solid/operations/hole.yml), [`Hole`](solid/steps/hole.yml) |

## solid/steps

You define a step with these, and add it to a solid with `+`.

| Name | What it is |
| --- | --- |
| [`Chamfer`](solid/steps/chamfer.yml) | Cut off edges, as a step that you define first. |
| [`Fillet`](solid/steps/fillet.yml) | Round edges, as a step that you define first. |
| [`Hole`](solid/steps/hole.yml) | One or more equal holes, as a step that you define first. |

## solid/edges

You choose edges or a face with these, for an operation.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Edges.along`](solid/edges/along.yml) | Choose the edges of a shape that run in one direction. | [`Solid.chamfer`](solid/operations/chamfer.yml), [`Solid.fillet`](solid/operations/fillet.yml), [`Chamfer`](solid/steps/chamfer.yml), [`Fillet`](solid/steps/fillet.yml) |
| [`Edges.around`](solid/edges/around.yml) | Choose every edge of a face. | [`Solid.chamfer`](solid/operations/chamfer.yml), [`Solid.fillet`](solid/operations/fillet.yml), [`Chamfer`](solid/steps/chamfer.yml), [`Fillet`](solid/steps/fillet.yml) |
| [`Edges.between`](solid/edges/between.yml) | Choose the edges where two faces meet. | [`Solid.chamfer`](solid/operations/chamfer.yml), [`Solid.fillet`](solid/operations/fillet.yml), [`Chamfer`](solid/steps/chamfer.yml), [`Fillet`](solid/steps/fillet.yml) |
| [`Swept.face`](solid/edges/face.yml) | Return the face that one segment of an outline made. |  |
| [`this`](solid/edges/this.yml) | The shape that you work on: the one before the dot. | [`Solid.draft`](solid/operations/draft.yml), [`Solid.hole`](solid/operations/hole.yml), [`Solid.shell`](solid/operations/shell.yml), [`Solid.split`](solid/operations/split.yml), [`Hole`](solid/steps/hole.yml), [`Edges.around`](solid/edges/around.yml), [`Edges.between`](solid/edges/between.yml), [`Solid.mirror`](solid/placement/mirror.yml) |

## solid/placement

You call these on a solid, to move or turn it.

| Name | What it is |
| --- | --- |
| [`Solid.at`](solid/placement/at.yml) | Put this solid with its origin at a position, wherever it was. |
| [`Solid.mirror`](solid/placement/mirror.yml) | Mirror steps of this solid, or with only a plane return its mirror image. |
| [`Solid.move`](solid/placement/move.yml) | Move this solid by a distance, from where it is now. |
| [`Solid.rotate`](solid/placement/rotate.yml) | Rotate this solid around its own origin. |

## sketch

You draw on this.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Sketch`](sketch/sketch.yml) | A drawing on a plane or on a flat face of a shape. | [`Sketch.loft`](sketch/operations/loft.yml) |

## sketch/shapes

You draw these on a sketch.

| Name | What it is |
| --- | --- |
| [`Circle`](sketch/shapes/circle.yml) | A circle with its center at the origin of the sketch. |
| [`Ellipse`](sketch/shapes/ellipse.yml) | An ellipse with its center at the origin of the sketch. |
| [`Outline`](sketch/shapes/outline.yml) | The area inside lines and arcs, drawn one after the other. |
| [`Rectangle`](sketch/shapes/rectangle.yml) | A rectangle with its center at the origin of the sketch. |
| [`RegularPolygon`](sketch/shapes/regular_polygon.yml) | A shape with equal sides and its center at the origin of the sketch. |
| [`Slot`](sketch/shapes/slot.yml) | A slot along the x of the sketch, with its center at the origin. |
| [`Text`](sketch/shapes/text.yml) | One line of text with its middle at the origin of the sketch. |

## sketch/outline

You call these on an outline, one after the other.

| Name | What it is |
| --- | --- |
| [`Outline.arc_to`](sketch/outline/arc_to.yml) | Draw an arc to a point on the sketch, through another point. |
| [`Outline.close`](sketch/outline/close.yml) | Draw the last line, back to the start, and finish the outline. |
| [`Outline.down`](sketch/outline/down.yml) | Draw a line down. |
| [`Outline.left`](sketch/outline/left.yml) | Draw a line to the left. |
| [`Outline.line_by`](sketch/outline/line_by.yml) | Draw a line to a point that is this far from here. |
| [`Outline.line_to`](sketch/outline/line_to.yml) | Draw a line to a point on the sketch. |
| [`Outline.right`](sketch/outline/right.yml) | Draw a line to the right. |
| [`Outline.up`](sketch/outline/up.yml) | Draw a line up. |

## sketch/operations

You call these on what you drew, or on the sketch.

| Name | What it is |
| --- | --- |
| [`Profile.copy`](sketch/operations/copy.yml) | Return an equal shape at the same place, which is drawn as well. |
| [`a - b`](sketch/operations/cut.yml) | Remove the area of other from this shape. |
| [`Sketch.extrude`](sketch/operations/extrude.yml) | Make a solid by giving the drawing a height. |
| [`a & b`](sketch/operations/intersect.yml) | Keep only the area that this shape and other share. |
| [`a + b`](sketch/operations/join.yml) | Join this shape and other into one shape. |
| [`Sketch.loft`](sketch/operations/loft.yml) | Make a solid from this drawing to the one on another sketch. |
| [`Profile.pattern`](sketch/operations/pattern.yml) | Return this shape and its copies, together as one shape. |
| [`Sketch.revolve`](sketch/operations/revolve.yml) | Make a solid by turning the drawing once around an axis of the sketch. |

## sketch/placement

You call these on a shape on a sketch, to move or turn it.

| Name | What it is |
| --- | --- |
| [`Profile.at`](sketch/placement/at.yml) | Put this shape with its origin at a position on the sketch. |
| [`Profile.mirror`](sketch/placement/mirror.yml) | Return the mirror image of this shape, as a second one on the sketch. |
| [`Profile.move`](sketch/placement/move.yml) | Move this shape on the sketch by a distance, from where it is now. |
| [`Profile.rotate`](sketch/placement/rotate.yml) | Rotate this shape on the sketch around its own origin. |

## geometry

You give these to something else. By themselves they do nothing.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Align`](geometry/align.yml) | The part of a text that is at its origin. | [`Text`](sketch/shapes/text.yml) |
| [`Anchor`](geometry/anchor.yml) | A point on the bounding box of a basic shape. | [`Box`](solid/shapes/box.yml), [`Cone`](solid/shapes/cone.yml), [`Cylinder`](solid/shapes/cylinder.yml), [`Sphere`](solid/shapes/sphere.yml), [`TaperedBox`](solid/shapes/tapered_box.yml), [`Torus`](solid/shapes/torus.yml) |
| [`Axis`](geometry/axis.yml) | A direction, for example of a cylinder. | [`Cone`](solid/shapes/cone.yml), [`Cylinder`](solid/shapes/cylinder.yml), [`Edges.along`](solid/edges/along.yml), [`Sketch.revolve`](sketch/operations/revolve.yml), [`Profile.mirror`](sketch/placement/mirror.yml), [`Circular`](geometry/circular.yml) |
| [`Circular`](geometry/circular.yml) | Copies around an axis, which turn along. | [`Solid.pattern`](solid/operations/pattern.yml), [`Profile.pattern`](sketch/operations/pattern.yml) |
| [`Linear`](geometry/linear.yml) | Copies in a row, each one step further. | [`Solid.pattern`](solid/operations/pattern.yml), [`Profile.pattern`](sketch/operations/pattern.yml) |
| [`Plane`](geometry/plane.yml) | A plane to draw on, through the origin. | [`Solid.split`](solid/operations/split.yml), [`Solid.mirror`](solid/placement/mirror.yml), [`Sketch`](sketch/sketch.yml) |
| [`Plane.offset`](geometry/plane_offset.yml) | Return a parallel plane, moved to the side that this plane faces. |  |
| [`Rectangular`](geometry/rectangular.yml) | Copies in rows and columns. | [`Solid.pattern`](solid/operations/pattern.yml), [`Profile.pattern`](sketch/operations/pattern.yml) |

## component

You make a part with these, and say what it is made of.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Compensation`](component/compensation.yml) | How much a printer makes each side of a part too large. | [`Dovetail.groove`](solid/shapes/dovetail_groove.yml), [`Dovetail.rail`](solid/shapes/dovetail_rail.yml), [`component`](component/component_class.yml), [`grow`](component/grow.yml), [`shrink`](component/shrink.yml) |
| [`Component`](component/component.yml) | A part with a name. Make its solids, and the components in it, in a with block. |  |
| [`component`](component/component_class.yml) | Make components of a class of your own, instead of solids. |  |
| [`grow`](component/grow.yml) | Return the size of a hole that is right after printing. |  |
| [`Material`](component/material.yml) | What a component is made of, so that the CAD program knows its mass. | [`Component`](component/component.yml), [`component`](component/component_class.yml) |
| [`Materials`](component/materials.yml) | The materials that SolidCraft and MitCAD both know. | [`Component`](component/component.yml), [`component`](component/component_class.yml) |
| [`shrink`](component/shrink.yml) | Return the size of a pin that is right after printing. |  |

## component/operations

You call these on a component.

| Name | What it is |
| --- | --- |
| [`Component.copy`](component/operations/copy.yml) | Return the same part once more, at the same place. |

## component/placement

You call these on a component, to move or turn it.

| Name | What it is |
| --- | --- |
| [`Component.at`](component/placement/at.yml) | Put this component with its origin at a position, wherever it was. |
| [`Component.move`](component/placement/move.yml) | Move this component by a distance, from where it is now. |
| [`Component.rotate`](component/placement/rotate.yml) | Rotate this component around its own origin. |

## parameter

You make sizes that you can change in the CAD program.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Configuration`](parameter/configuration.yml) | A name, and the values that parameters have under that name. | [`Configurations`](parameter/configurations.yml) |
| [`Configurations`](parameter/configurations.yml) | A model with a table of sizes, from which you choose in the CAD program. |  |
| [`Parameter`](parameter/parameter.yml) | A size with a name in the CAD program, where you can change it. |  |
| [`Type`](parameter/type.yml) | What the number of a parameter means. | [`Parameter`](parameter/parameter.yml) |

## parameter/cadmath

You calculate with parameters.

| Name | What it is |
| --- | --- |
| [`cadmath.abs`](parameter/cadmath/abs.yml) | Return a number without its minus sign. |
| [`cadmath.atan`](parameter/cadmath/atan.yml) | Return the angle in degrees that has this tangent. |
| [`cadmath.ceil`](parameter/cadmath/ceil.yml) | Return the whole number above a number. |
| [`cadmath.cos`](parameter/cadmath/cos.yml) | Return the cosine of an angle in degrees. |
| [`cadmath.floor`](parameter/cadmath/floor.yml) | Return the whole number below a number. |
| [`cadmath.max`](parameter/cadmath/max.yml) | Return the largest number. |
| [`cadmath.min`](parameter/cadmath/min.yml) | Return the smallest number. |
| [`cadmath.round`](parameter/cadmath/round.yml) | Return the nearest whole number; a half goes away from zero. |
| [`cadmath.sin`](parameter/cadmath/sin.yml) | Return the sine of an angle in degrees. |
| [`cadmath.sqrt`](parameter/cadmath/sqrt.yml) | Return the square root of a number. |
| [`cadmath.tan`](parameter/cadmath/tan.yml) | Return the tangent of an angle in degrees. |
| [`cadmath.value`](parameter/cadmath/value.yml) | Return only the number that a parameter has now, without the link. |

## helpers

Short calculations.

| Name | What it is |
| --- | --- |
| [`half`](helpers/half.yml) | Return half of a number. |
| [`midpoint`](helpers/midpoint.yml) | Return the number in the middle between two numbers. |

## forge

You load, build and measure a model with these.

| Name | What it is | Used by |
| --- | --- | --- |
| [`Forge.build`](forge/build.yml) | Translate the whole model, then build it in an empty design. |  |
| [`Forge`](forge/forge.yml) | Load models and build them with one configured backend. |  |
| [`Forge.list_files`](forge/list_files.yml) | List the files that a model uses, without running it. |  |
| [`Forge.load_model`](forge/load_model.yml) | Run a model file and return its model tree. |  |
| [`Forge.measure`](forge/measure.yml) | Measure every solid in the design. |  |
| [`MitCad`](forge/mitcad.yml) | Build a model in MitCAD, in one of its own or in one that is already open. | [`Forge`](forge/forge.yml) |
| [`Forge.picture`](forge/picture.yml) | Draw the design and return a PNG file. |  |
| [`Forge.save`](forge/save.yml) | Save the design; the ending of the file name chooses the kind of file. |  |
| [`SolidCraft`](forge/solidcraft.yml) | Build a model in SolidCraft, in one of its own or in one that is already open. | [`Forge`](forge/forge.yml) |

## forge/results

You get these back. You do not make them yourself.

| Name | What it is | Used by |
| --- | --- | --- |
| [`ListedFile`](forge/results/listed_file.yml) | A file that a model uses, or the model itself. |  |
| [`ListedImport`](forge/results/listed_import.yml) | One import of a model file, and the file that it means. | [`ListedFile`](forge/results/listed_file.yml) |
| [`Message`](forge/results/message.yml) | One command or question to a CAD program, with its answer. | [`MitCad`](forge/mitcad.yml), [`SolidCraft`](forge/solidcraft.yml) |

# Detailed design

For every function: what the CAD programs do themselves, what CBF chose, and which probe shows it.
The definition of a function in `api/` names its choices.

| Page | About |
| --- | --- |
| [Solids](solids.md) | basic solids, and where they are |
| [Sketches](sketches.md) | drawing, and making a solid of it |
| [Text](text.md) | letters on a sketch |
| [Combining](combining.md) | cut, join and intersect |
| [Edges](edges.md) | fillet and chamfer |
| [Steps](steps.md) | a hole, a fillet or a chamfer that you define first |
| [Holes](holes.md) | drilling in a face |
| [Shell](shell.md) | making a solid hollow |
| [Draft](draft.md) | tilting faces |
| [Scale](scale.md) | making a solid larger or smaller |
| [Split](split.md) | choosing one side of a solid |
| [Loft](loft.md) | from one sketch to another |
| [Dovetail](dovetail.md) | a rail and a groove that fit |
| [Cutting through everything](through.md) | an extrude without a size |
| [Patterns](patterns.md) | copies of a solid or a 2D shape |
| [Mirror](mirror.md) | the mirror image of a solid or a 2D shape |
| [Components](components.md) | parts with a name, a color and a material, and more places for one part |
| [Parameters](parameters.md) | sizes with a name that you can change in the CAD program |
| [Configurations](configurations.md) | one model in several sizes |
| [Building](forge.md) | designs, units, measuring and saving |
| [Probes](probes.md) | all probes, with the choices that came from them |

CBF should work the way you do in CAD. So a choice says when it differs from that:

- **Native**: one command of the program does this.
- **CBF adds this**: the program cannot do it in one command, and CBF does something for it.
- **Refused**: not every program can do it, or it does not fit how CBF works, and CBF says so.
- **Later**: we know how the programs behave, but CBF does nothing with it yet. The issue says more, and it is in
  the list of [what CBF cannot do](../guide/limits.md).

The version behind a program is the one that the probe ran with. "No probe" means that nothing holds
that line yet. When a program gets a new version, run the probes again. If an answer changes, the
index of the probes leads to the choices that have to be looked at again.

# A face that a pattern itself made, in MitCAD

**Kind:** a mistake, in MitCAD. CBF stops with `AttributeError: 'Grid' object has no attribute 'shape'`.

- **Smallest example.** There is none yet. The edge coupler with the patch of #88 goes wrong, and
  `tests/unit/test_patterns.py` has the name of such a face.
- **Why.** CBF remembers a shape for most features, and a layout for a pattern. For a face with only the name of the
  pattern, it asked the layout for a shape.
- **Solution.** Such a face is a made face, like one that CBF does not know. The model then builds.
- **Measured** in configuration Medium: 11788.369 mm3 in SolidCraft and 11788.389 mm3 in MitCAD.

**Not solved here**, so the issue stays open:

- MitCAD refuses the configuration Large, because an edge of a fillet is gone there. It gives a message.
- In Small the volumes differ: 4229.436 mm3 in SolidCraft and 4222.445 mm3 in MitCAD. The issue says that SolidCraft
  loses a fillet after switching.

# Mirror a cut through everything in MitCAD

**Kind:** a mistake, in MitCAD. It is refused with a message.

This is solved together with #82, in [choose, repeat and mirror every step](82-choose-and-repeat-steps.md).

- **Why it went wrong.** The plane of a mirrored sketch in MitCAD always has x, y and its normal the usual way around. CBF
  gave the direction for a plane that is an image, so the cut went away from the plate.
- **Solution.** The program mirrors the cut. When only the image is cut, CBF draws it on a real plane.
- **Ready when** the L of #98 is at its right place in both programs, and a row and a slanted plane work too.

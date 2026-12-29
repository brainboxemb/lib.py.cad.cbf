"""Find the edges and faces that a command needs in MitCAD, just before it runs.

---
architecture: [ARCH-EDGE-01, ARCH-BACKEND-01]
"""

from cbf.backends.base import Command
from cbf.backends.edges import Edge, Made, find, find_open
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.names import faces_of, is_face, sides_of
from cbf.backends.mitcad.translate import complete
from cbf.backends.plan import ChosenFace, Layout
from cbf.errors import NotSupportedError


def choose_edges(
    design: Design, command: Command, made: dict[str, Made | Layout]
) -> Command:
    """Choose the edges by the names that they have at this moment."""
    body = command.params["def"]["body"]
    merged = {
        name: face["names"]
        for face in design.query("faces", body=body)
        for name in face["names"]
    }
    smooth = _smooth_edges(design, body)
    names = [row["name"] for row in design.query("edges", body=body)]
    edges = [
        Edge(name, sides_of(name, made, merged), is_smooth=name in smooth)
        for name in names
        if name  # The point of a cone or a dome is an edge without a name.
    ]
    found = find(command.finish, edges)
    if not command.finish.tangent_chain:
        _refuse_other_edges(design, command, found)
    return complete(command, edges=found)


def choose_open_faces(
    design: Design, command: Command, made: dict[str, Made | Layout]
) -> Command:
    """Choose the faces that are taken away, by the names that they have now.

    ---
    rules: [SHELL-02]
    """
    body = command.params["def"]["body"]
    faces = {
        face["names"][0]: faces_of(face["names"], made)
        for face in design.query("faces", body=body)
    }
    return complete(command, faces=find_open(command.hollow, faces))


def face_names(
    design: Design, body: str, chosen: ChosenFace, made: dict[str, Made | Layout]
) -> list[str]:
    """Return every name in the body for a face that the author chose.

    A face that was split has more than one, and one that is gone has none.
    """
    return [
        name
        for face in design.query("faces", body=body)
        for name in face["names"]
        if is_face(name, chosen, made)
    ]


def _smooth_edges(design: Design, body: str) -> set[str]:
    """Ask for the edges whose faces run on into each other.

    ---
    rules: [EDGE-07]
    probes: [PROBE-SMOOTH-02]
    """
    asked = {"bodies": [{"body": body}], "angle": 1}
    edges = design.query("edge_continuity", **asked)["edges"]
    return {edge["edge"] for edge in edges if edge["class"] in ("g1", "g2")}


def _refuse_other_edges(design: Design, command: Command, found: list[str]) -> None:
    """Refuse a fillet that would round more edges than the model chose.

    MitCAD always goes on along a smooth chain, and has no setting to stop it.

    ---
    rules: [EDGE-06]
    probes: [PROBE-FILLET-02]
    """
    body = command.params["def"]["body"]
    chains = design.query("tangent_chains", body=body)["chains"]
    others = {
        edge for chain in chains if set(chain) & set(found) for edge in chain
    } - set(found)
    if others:
        raise NotSupportedError(
            f"{command.place}MitCAD would also change {len(others)} edges that run "
            "on smoothly from the chosen ones. Choose those edges too, or allow it "
            "with tangent_chain=True."
        )

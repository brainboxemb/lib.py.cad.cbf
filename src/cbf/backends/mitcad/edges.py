"""Find the edges and faces that a command needs in MitCAD, just before it runs.

---
architecture: [ARCH-EDGE-01, ARCH-BACKEND-01]
"""

from cbf.backends.base import Command
from cbf.backends.edges import Edge, Made, Side, find, find_open
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.names import faces_of, is_face, sides_of
from cbf.backends.mitcad.translate import complete
from cbf.backends.plan import ChosenFace, Layout
from cbf.backends.tilting import find_tilted
from cbf.errors import NotSupportedError


def choose_edges(
    design: Design, command: Command, made: dict[str, Made | Layout]
) -> Command:
    """Choose the edges by the names that they have at this moment."""
    _, edges = _look_at(design, command.params["def"]["body"], made)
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
    faces, _ = _look_at(design, command.params["def"]["body"], made)
    return complete(command, faces=find_open(command.hollow, faces))


def choose_tilted_faces(
    design: Design, command: Command, made: dict[str, Made | Layout]
) -> Command:
    """Choose the faces that a draft tilts, and to which side of the fixed plane.

    ---
    rules: [DRAFT-01, DRAFT-02]
    """
    definition = command.params["def"]
    found, away = find_tilted(
        command.tilted, *_look_at(design, definition["body"], made)
    )
    if isinstance(definition["plane"], str):  # A construction plane has its own normal.
        normal = command.tilted.fixed.direction((0.0, 0.0, 1.0))
        return complete(command, faces=found, flip=tuple(away) != tuple(normal))
    plane = {**definition["plane"], "normal": list(away)}
    return complete(command, faces=found, plane=plane)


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


def _look_at(
    design: Design, body: str, made: dict[str, Made | Layout]
) -> tuple[dict[str, Side], list[Edge]]:
    """Return the faces of a body by name, and its edges, as they are now."""
    rows = design.query("faces", body=body)
    merged = {name: face["names"] for face in rows for name in face["names"]}
    smooth = _smooth_edges(design, body)
    edges = [
        Edge(
            row["name"],
            sides_of(row["name"], made, merged),
            is_smooth=row["name"] in smooth,
            points=tuple(tuple(row[end]) for end in ("start", "end") if end in row),
        )
        for row in design.query("edges", body=body, geometry=True)
        if row["name"]  # The point of a cone or a dome is an edge without a name.
    ]
    faces = {face["names"][0]: faces_of(face["names"], made) for face in rows}
    return faces, edges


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

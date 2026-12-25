"""Hunter's shed. The door and all its fittings use the kit's existing shield transform."""
import math

from kit import GREY, box, cel, flat, ink, mesh


def _wooden_door(rest, iron):
    boards = (
        cel('Larch', '#d58845', '#a05435', '#f7be76', deep='#743a32'),
        cel('LarchHeart', '#b96b38', '#8d4733', '#ecaa65', deep='#653237'),
    )
    brace = cel('Oak', '#e7aa65', '#bd7445', '#ffcf88', deep='#8d5038')
    grain = flat('WoodChecks', '#512833')
    door = ink(box('Door', rest, (2.3, .06, 2.4), grain, .01), .025)
    parts = []

    def fit(name, center, size, mat, outline=0):
        obj = box(name, center, size, mat, .006)
        obj.parent = door
        parts.append(ink(obj, outline) if outline else obj)
        return obj

    # Each plank shows on both faces. The dark core fills the gaps as the shield turns.
    verts, faces = [], []
    for i in range(7):
        x = (i - 3) * .325
        fit('DoorPlank', (x, 0, 0), (.311, .066, 2.37), boards[i % 2])
        if not GREY:
            # Tapered checks run with the grain. Mirror the winding on the reverse face.
            for side in (-1, 1):
                for dx, z, length in ((-.09, 1.17, -.22 - .11 * (i % 3)),
                                      (.08, -1.17, .36 + .1 * (i % 4)),
                                      (-.045, -.52 + .16 * (i % 5), .32)):
                    start = len(verts)
                    for u, v in ((0, 0), (.019, .32), (.009, 1), (.005, .42)):
                        verts.append((x + dx + u, side * .035, z + length * v))
                    face = tuple(range(start, start + 4))
                    faces.append(face if side * length < 0 else face[::-1])
    if faces:
        checks = mesh('DoorGrain', verts, faces, grain)
        checks.parent = door
        parts.append(checks)

    for side in (-1, 1):
        # A timber Z, two short strap hinges and a low pull by the recorded hand strike.
        for z in (-.88, .88):
            fit('DoorRail', (0, side * .052, z), (2.2, .04, .18), brace, .009)
            fit('DoorHinge', (.87, side * .082, z), (.54, .024, .093), iron)
            for x in (.68, 1.04):
                fit('DoorStud', (x, side * .103, z), (.043, .022, .043), brace)
        depth = .014 if side < 0 else .048
        diagonal = fit('DoorBrace', (0, side * (.031 + depth / 2), 0), (2.39, depth, .17), brace, .005)
        diagonal.rotation_euler.y = side * math.atan2(.82, .87)
    # Keep the fittings on the fighter's side below his cheek during the pull.
    for x in (-.28, .04):
        fit('DoorPullMount', (x, -.064, -.72), (.057, .072, .057), iron)
    fit('DoorPull', (-.12, -.096, -.72), (.36, .044, .044), iron, .006)
    for z in (-.58, -.14):
        fit('DoorPullMount', (-.07, .084, z), (.084, .107, .073), iron)
    fit('DoorPull', (-.07, .134, -.36), (.054, .05, .49), iron, .007)
    return door, parts


def build_shed(rest):
    """Return fixed scenery, shield and child meshes separately for the two render passes."""
    x, y, z = rest
    fixed = []
    siding = cel('Cedar', '#835247', '#543443', '#ad7658', deep='#3e2839')
    trim = cel('Timber', '#995e41', '#643b39', '#c9976e', deep='#492c35')
    iron = cel('WroughtIron', '#50556a', '#242232', '#a3aabc', deep='#1d192b')
    roof = cel('Shingles', '#374960', '#24273c', '#7386a0', deep='#1b1b2c')
    dark = flat('ShedInterior', '#191525')
    pane = flat('WindowLight', '#eda356' if not GREY else '#a8a8b0')

    def beam(dx, dy, height, size, material, outline=0):
        obj = box('Shed', (x + dx, y + dy, height), size, material, .012)
        fixed.append(ink(obj, outline) if outline else obj)
        return obj

    # Recessed walls, open doorway and shadowed interior. Leave the low left jamb
    # set back where the last soldier lands against the building.
    beam(0, 4.06, 1.35, (5.34, .18, 2.7), dark)
    for side in (-1, 1):
        beam(side * 2.59, 2.41, 1.36, (.2, 3.28, 2.72), siding)
        beam(side * 2.61, .72, 1.38, (.23, .28, 2.76), trim, .018)
        beam(side * 1.99, .82, 1.34, (1.36, .12, 2.68), dark)
        for row in range(9):
            if side > 0 and 3 <= row <= 6:
                continue  # window bay
            beam(side * 1.96, .7, .15 + .3 * row, (1.28, .18, .289), siding)
        beam(side * 1.27, .73, 1.34, (.2, .27, 2.68), trim)
        foot = 1.0 if side < 0 else .03
        top = z + 1.24
        beam(side * 1.27, .34, (top + foot) / 2, (.18, .62, top - foot), trim, .015)
    beam(0, .39, z + 1.33, (2.89, .7, .21), trim, .018)
    beam(0, .68, .045, (2.36, .26, .09), trim)

    # Four small amber panes behind the crossbars.
    beam(1.96, .67, 1.5, (1.16, .055, 1.16), pane)
    for offset in (-.55, 0, .55):
        beam(1.96 + offset, .61, 1.5, (.08, .11, 1.21), trim)
        beam(1.96, .57, 1.5 + offset, (1.25, .13, .08), trim)
    beam(1.96, .54, .86, (1.35, .29, .11), trim, .012)

    # Closed triangular gable and pitched roof with projecting fascia.
    verts = [(x + dx, y + dy, h) for dy in (.63, 4.12)
             for dx, h in ((-2.69, 2.68), (2.69, 2.68), (0, 3.99))]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    fixed.append(mesh('ShedGable', verts, faces, siding))
    beam(0, .56, 3.32, (.17, .21, 1.28), trim)
    for side in (-1, 1):
        pitch = side * math.atan(.46)
        beam(side * 1.48, 2.29, 3.36, (3.27, 4.22, .19), roof, .024).rotation_euler.y = pitch
        beam(side * 1.48, .12, 3.32, (3.25, .17, .22), trim, .018).rotation_euler.y = pitch
    beam(0, 2.23, 4.10, (.26, 4.38, .16), roof, .016)
    door, details = _wooden_door(rest, iron)
    return fixed, door, details

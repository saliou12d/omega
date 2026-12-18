"""Generate original static glTF 2.0 blockouts in meters. Run python -m tools.build_city."""

import json
import struct
from pathlib import Path

from simulation.world import LOCALS, OPERATORS, SITES

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "port-meridian"
DARK = "#15263a"
STEEL = "#426079"
WHITE = "#dfe8e8"


def cube():
    # Counterclockwise triangles viewed from outside, flat normals.
    points = []
    normals = []
    for axis in range(3):
        for sign in (-1, 1):
            normal = [0.0] * 3
            normal[axis] = sign
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)):
                point = [0.0] * 3
                point[axis] = sign * 0.5
                point[(axis + 1) % 3] = sign * u * 0.5
                point[(axis + 2) % 3] = v * 0.5
                points.extend(point)
                normals.extend(normal)
    return struct.pack("<216f", *points, *normals)


class Scene:
    def __init__(self):
        self.nodes = []
        self.colors = []
        self.roots = []

    def group(self, name, position=(0, 0, 0), parent=None):
        idx = len(self.nodes)
        self.nodes.append({"name": name, "translation": position, "children": []})
        (self.roots if parent is None else self.nodes[parent]["children"]).append(idx)
        return idx

    def box(self, parent, name, color, pos, scale):
        if color not in self.colors:
            self.colors.append(color)
        self.nodes[parent]["children"].append(len(self.nodes))
        self.nodes.append(
            {
                "name": name,
                "mesh": self.colors.index(color),
                "translation": pos,
                "scale": scale,
            }
        )

    def export(self):
        blob = cube()
        materials = []
        meshes = []
        for i, col in enumerate(self.colors):
            linear = [(x / 255) ** 2.2 for x in bytes.fromhex(col[1:])]
            materials.append(
                {
                    "name": col,
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [*linear, 1],
                        "metallicFactor": 0,
                        "roughnessFactor": 0.78,
                    },
                }
            )
            meshes.append(
                {
                    "primitives": [
                        {"attributes": {"POSITION": 0, "NORMAL": 1}, "material": i}
                    ]
                }
            )
        doc = {
            "asset": {"version": "2.0", "generator": "Aegis Omega Ops"},
            "scene": 0,
            "scenes": [{"nodes": self.roots}],
            "nodes": self.nodes,
            "materials": materials,
            "meshes": meshes,
            "buffers": [{"byteLength": len(blob)}],
            "bufferViews": [
                {"buffer": 0, "byteOffset": offset, "byteLength": 432, "target": 34962}
                for offset in (0, 432)
            ],
            "accessors": [
                {
                    "bufferView": 0,
                    "componentType": 5126,
                    "count": 36,
                    "type": "VEC3",
                    "min": [-0.5] * 3,
                    "max": [0.5] * 3,
                },
                {"bufferView": 1, "componentType": 5126, "count": 36, "type": "VEC3"},
            ],
        }
        raw = json.dumps(doc, separators=(",", ":")).encode()
        raw += b" " * (-len(raw) % 4)
        return (
            struct.pack(
                "<4s4I", b"glTF", 2, 28 + len(raw) + len(blob), len(raw), 0x4E4F534A
            )
            + raw
            + struct.pack("<I4s", len(blob), b"BIN\0")
            + blob
        )


def person(scene, profile, at=(0, 0, 0)):
    name, role, coat, skin, hair = profile
    root = scene.group(name + " | " + role, at)
    body = scene.group("Chest", (0, 0.87, 0), root)
    scene.box(body, "Jacket", coat, (0, 0.27, 0), (0.46, 0.56, 0.27))
    scene.box(body, "Belt", DARK, (0, 0.02, 0), (0.47, 0.08, 0.28))
    scene.box(body, "Badge", WHITE, (0.12, 0.34, 0.145), (0.09, 0.12, 0.02))
    scene.box(body, "Collar", DARK, (0, 0.52, 0), (0.24, 0.08, 0.29))
    head = scene.group("Head", (0, 0.55, 0), body)
    scene.box(head, "Face", skin, (0, 0.18, 0), (0.315, 0.35, 0.30))
    scene.box(head, "Hair", DARK, (0, 0.344, -0.018), (0.335, 0.11, 0.325))
    if hair == 0:
        scene.box(head, "Bun", DARK, (0, 0.375, -0.15), (0.22, 0.19, 0.19))
    elif hair == 1:
        scene.box(head, "Fringe", "#503a37", (-0.07, 0.3, 0.135), (0.19, 0.084, 0.06))
    elif hair == 2:
        scene.box(head, "Bob", DARK, (0, 0.17, -0.135), (0.36, 0.34, 0.11))
    else:
        scene.box(head, "Cap", coat, (0, 0.31, 0.16), (0.35, 0.03, 0.19))
    for sign, label in [(-1, "Left"), (1, "Right")]:
        scene.box(head, "Eye", DARK, (sign * 0.075, 0.19, 0.155), (0.034, 0.04, 0.016))
        arm = scene.group(label + " shoulder", (sign * 0.302, 0.465, 0), body)
        scene.box(arm, "Sleeve", coat, (0, -0.16, 0), (0.137, 0.39, 0.2))
        elbow = scene.group(label + " elbow", (0, -0.35, 0), arm)
        scene.box(elbow, "Cuff", DARK, (0, -0.112, 0), (0.132, 0.23, 0.17))
        scene.box(elbow, "Hand", skin, (0, -0.29, 0), (0.116, 0.145, 0.16))
        hip = scene.group(label + " hip", (sign * 0.119, 0.87, 0), root)
        scene.box(hip, "Thigh", DARK, (0, -0.195, 0), (0.208, 0.40, 0.235))
        knee = scene.group(label + " knee", (0, -0.4, 0), hip)
        scene.box(knee, "Shin", "#273b50", (0, -0.185, 0), (0.18, 0.37, 0.20))
        scene.box(knee, "Boot", "#12202e", (0, -0.405, 0.047), (0.192, 0.13, 0.31))


def building(scene, key, at=(0, 0, 0)):
    site = SITES[key]
    root = scene.group(site.name, at)

    def part(label, color, position, size):
        scene.box(root, label, color, position, size)

    trim = site.color
    height = site.floors * 3.4
    part("Foundation", STEEL, (0, 0.06, 0), (18, 0.12, 12))
    part("Roof", STEEL, (0, height, 0), (18.5, 0.32, 12.4))
    part("Roof trim", trim, (0, height - 0.28, 6.12), (18.4, 0.22, 0.21))
    part("Rear wall", DARK, (0, height / 2, -5.9), (18, height, 0.2))
    for side in (-1, 1):
        part("Side", STEEL, (side * 8.9, height / 2, 0), (0.2, height, 12))
        part("Entry wing", DARK, (side * 5.25, 1.7, 5.9), (7.5, 3.4, 0.2))
        part("Entry light", trim, (side * 1.52, 1.5, 6.05), (0.12, 3, 0.13))
    part("Door lintel", trim, (0, 3.22, 6.2), (4.5, 0.28, 1.7))
    part("Desk", STEEL, (0, 0.64, -2.7), (6, 1, 1.1))
    for i in (-2, 0, 2):
        part("Terminal", DARK, (i, 1.65, -2.7), (1.6, 1, 0.15))
        part("Display", trim, (i, 1.65, -2.61), (1.42, 0.84, 0.04))
    for floor in range(site.floors):
        y = floor * 3.4
        if floor:
            part("Facade", STEEL, (0, y + 1.7, 5.9), (18, 3.4, 0.2))
            part("Slab", STEEL, (0, y, 0), (18, 0.22, 12))
        for x in (-7.5, -5, -2.5, 0, 2.5, 5, 7.5):
            if floor or x:
                part(
                    "Window",
                    trim if (floor + x) % 3 == 0 else "#538aa6",
                    (x, y + 1.79, 6.05),
                    (1.75, 1.62, 0.12),
                )
        for side in (-1, 1):
            for z in (-4, -2, 0, 2, 4):
                part(
                    "Side glazing",
                    "#538aa6",
                    (side * 9.02, y + 1.8, z),
                    (0.11, 1.61, 1.55),
                )
    if key == "hospital":
        part("Cross", trim, (0, height - 1.6, 6.23), (2, 0.55, 0.18))
        part("Cross", trim, (0, height - 1.6, 6.25), (0.55, 2, 0.19))
    elif key == "bank":
        for x in (-8, -5, -2, 2, 5, 8):
            part("Column", WHITE, (x, height / 2, 6.5), (0.48, height, 0.6))
        part("Portico", trim, (0, height, 6.6), (18.6, 0.59, 1.8))
    elif key in ("soc", "noc"):
        for x in [-5, 5] if key == "noc" else [0]:
            part("Antenna", WHITE, (x, height + 1.8, 0), (0.16, 3.6, 0.16))
            part("Beacon", trim, (x, height + 3.65, 0), (0.45, 0.4, 0.45))
    elif key == "campus":
        for x in range(-7, 8, 2):
            part("Planter", "#5a9370", (x, height + 0.55, 3), (1.7, 0.8, 2))
    elif key == "data":
        for x in range(-6, 7, 3):
            part("Cooling unit", WHITE, (x, height + 0.75, 0), (2, 1.25, 5.5))
            part("Rack", DARK, (x, 1.3, -4.8), (1.1, 2.4, 0.8))
    elif key == "hq":
        part("Crown", DARK, (0, height + 1, 0), (12, 2, 7))
        part("Mast", WHITE, (0, height + 3.5, 0), (0.16, 3, 0.16))
        part("Flag", trim, (1.25, height + 4.4, 0), (2.5, 1.1, 0.07))
    elif key == "grc":
        for x in (-8, -4, 4, 8):
            part("Fin", trim, (x, height / 2, 6.3), (0.22, height, 0.75))
    elif key == "lab":
        part("Lab canopy", trim, (0, 3.48, 6.6), (16, 0.22, 2.45))


def models():
    combined = Scene()
    ground = combined.group("Port Meridian")
    combined.box(ground, "Asphalt", "#293c4a", (0, -0.15, 0), (92, 0.25, 74))
    for i, (key, site) in enumerate(SITES.items()):
        x, z = 30 * (i % 3 - 1), 24 * (i // 3 - 1)
        combined.box(ground, "Pavement", "#87949e", (x, -0.045, z), (24, 0.09, 18))
        model = Scene()
        building(model, key)
        yield "buildings/" + key, model.export()
        building(combined, key, (x, 0, z))
        for j, contact in enumerate(LOCALS[key]):
            _, _, _, skin, hair = OPERATORS[(i + j) % 4]
            profile = (
                contact.name,
                contact.role,
                site.color if not j else "#f4af64",
                skin,
                hair,
            )
            model = Scene()
            person(model, profile)
            yield "npcs/" + contact.name.lower().replace(" ", "-"), model.export()
            person(combined, profile, (x + 3 * j, 0.12, z))
    for i, profile in enumerate(OPERATORS):
        model = Scene()
        person(model, profile)
        yield "players/" + profile[0].lower().replace(" ", "-"), model.export()
        person(combined, profile, (-3 + i * 2, 0, 8))
    yield "port-meridian", combined.export()


if __name__ == "__main__":
    for key, content in models():
        path = OUTPUT / (key + ".glb")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        print(path.name)

import json
import struct

from tools.build_city import OUTPUT, models


def test_glb_assets():
    generated = dict(models())
    assert len(generated) == 26
    for name, data in generated.items():
        assert (OUTPUT / (name + ".glb")).read_bytes() == data
        magic, version, length, size, kind = struct.unpack_from("<4s4I", data)
        assert (magic, version, length, kind) == (b"glTF", 2, len(data), 0x4E4F534A)
        doc = json.loads(data[20 : 20 + size])
        assert struct.unpack_from("<I4s", data, 20 + size) == (864, b"BIN\0")
        assert len(data) == size + 28 + 864
        stack = doc["scenes"][0]["nodes"].copy()
        seen = set()
        while stack:
            idx = stack.pop()
            assert idx not in seen
            seen.add(idx)
            node = doc["nodes"][idx]
            if "mesh" in node:
                assert min(node["scale"]) > 0
                primitive = doc["meshes"][node["mesh"]]["primitives"][0]
                assert primitive["material"] < len(doc["materials"])
            else:
                assert node["children"]
                stack.extend(node["children"])
        assert len(seen) == len(doc["nodes"])
        if name == "port-meridian":
            assert len(doc["scenes"][0]["nodes"]) == 26


def test_face_normals():
    raw = dict(models())["port-meridian"][-864:]
    vertices = list(struct.iter_unpack("<fff", raw))
    for i in range(0, 36, 3):
        a, b, c = vertices[i : i + 3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = tuple(u[j - 2] * v[j - 1] - u[j - 1] * v[j - 2] for j in range(3))
        assert vertices[36 + i : 39 + i] == [n] * 3

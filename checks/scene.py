"""Inspect one of the seven Signal Harbor cases in an offline Blender process.

Only work on an in-memory copy. No save, rendering, imports from the .blend,
or file access outside the project is needed for this test.
"""
import bpy
import csv
import json
import hashlib
import math
import sys
from pathlib import Path


root = Path(__file__).resolve().parents[1] / "SignalHarbor"
filename = root / "SignalHarbor.blend"
case = sys.argv[sys.argv.index("--") + 1]
assert __debug__ and bpy.app.background and not bpy.app.online_access
assert Path(bpy.data.filepath).resolve() == filename
assert case in ("packed", "intact", "rest", "fork", "gap", "north", "south")
meta = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
assert hashlib.sha256(filename.read_bytes()).hexdigest() == meta["sha256"]
s = bpy.context.scene
w = s.rigidbody_world
cache = w.point_cache
assert cache.is_baked and not cache.use_disk_cache
s.frame_set(20)
assert cache.is_baked and not cache.is_outdated
s.frame_set(1)
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 216, 24)
assert (cache.frame_start, cache.frame_end) == (19, 216)
assert (w.substeps_per_frame, w.solver_iterations) == (12, 32)
assert not bpy.utils.blend_paths() and not bpy.data.libraries
assert not bpy.data.texts and not any(im.filepath for im in bpy.data.images)
assert not bpy.data.sounds and not bpy.data.movieclips and not s.sequence_editor
assert not bpy.data.armatures
assert not any(m.type == "NODES" for x in s.objects for m in x.modifiers)
markers = sorted([m.frame, m.camera.name] for m in s.timeline_markers if m.camera)
assert markers == meta["markers"]
assert (len(s.objects), len(bpy.data.materials), len(bpy.data.cameras)) == (180, 26, 7)
tiles = {o.name: o for o in w.collection.objects if o.rigid_body.type == "ACTIVE"}
assert len(tiles) == len({o.data.name for o in tiles.values()}) == 60
assert len(w.collection.objects) == 61
assert s.objects["Deck.Contact"].rigid_body.type == "PASSIVE"
for name, obj in tiles.items():
    assert obj.rigid_body.enabled and not obj.rigid_body.kinematic
    assert obj.rigid_body.collision_shape == "BOX" and not obj.animation_data
    assert [m.type for m in obj.modifiers] == ["BEVEL", "WEIGHTED_NORMAL"]
    assert len(obj.children) == 1 and obj.children[0].name == name + " / inlay"

lamps = [bpy.data.materials["Bay | " + k].node_tree
         for k in ("Signal N", "Signal S", "Fresnel lens")]
for tree, expected in zip(lamps, [{"North.27"}, {"South.27"}, {"North.27", "South.27"}]):
    ds = list(tree.animation_data.drivers)
    assert len(ds) == 1 and not tree.animation_data.action
    targets = [v.targets[0] for v in ds[0].driver.variables]
    assert all(t.transform_type == "LOC_Z" and t.transform_space == "WORLD_SPACE" for t in targets)
    assert {t.id.name for t in targets} == expected


def strengths(graph):
    return [round(tree.evaluated_get(graph).nodes["Principled BSDF"].inputs["Emission Strength"].default_value, 3)
            for tree in lamps]


if case == "packed":
    print("CHECK Blender={} objects={} materials={} cameras={} external={} active={} passive=1 cache=19..216".format(
        bpy.app.version_string, len(s.objects), len(bpy.data.materials), len(bpy.data.cameras),
        len(bpy.utils.blend_paths()), len(tiles)), flush=True)
else:
    bpy.ops.ptcache.free_bake_all()
    assert not cache.is_baked
    remove = {"fork": ["Entry.06"], "gap": ["Entry.05", "Entry.06"],
              "north": ["North.13", "North.14"], "south": ["South.13", "South.14"]}
    for name in remove.get(case, []):
        obj = tiles.pop(name)
        for child in list(obj.children):
            bpy.data.objects.remove(child, do_unlink=True)
        bpy.data.objects.remove(obj, do_unlink=True)
    if case == "rest":
        tiles["Entry.01"].rotation_euler = (0, 0, 0)
        tiles["Entry.01"].location.z = 0.50045
    bpy.context.view_layer.update()
    bpy.ops.ptcache.bake_all(bake=True)
    assert cache.is_baked

cross = {name: None for name in tiles}
for frame in range(1, 217):
    s.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    assert s.camera.name == [name for tick, name in markers if tick <= frame][-1]
    for name, tile in tiles.items():
        if cross[name] is not None:
            continue
        z = tile.evaluated_get(graph).matrix_world.to_3x3().col[2].normalized().z
        if z <= math.sqrt(0.5):
            cross[name] = frame
    if frame == 169 and case == "packed":
        n, b, t = strengths(graph)
        assert n < 0.1 and b > 7 and t < 0.1
        print(f"CHECK frame=169 red={n} blue={b} beacon={t}", flush=True)

with (root / "crossings.csv").open(encoding="utf-8", newline="") as source:
    table = {row["body"]: row[case] for row in csv.DictReader(source)}
assert set(tiles) == {name for name, value in table.items() if value != "removed"}
offsets = []
for name, value in cross.items():
    if table[name] == "":
        assert value is None, (case, name, value)
    else:
        assert value is not None, (case, name)
        offsets.append(abs(value - int(table[name])))
if case == "packed":
    assert max(offsets) == 0
with (root / "experiments.csv").open(encoding="utf-8", newline="") as src:
    ref = next(row for row in csv.DictReader(src) if row["case"] == case)
counts = [sum(t is not None for key, t in cross.items() if key.startswith(lane + "."))
          for lane in ("Entry", "North", "South")]
assert counts == [int(ref[k + "_count"]) for k in ("entry", "north", "south")]
end = strengths(graph)
assert all(abs(x - float(ref[k])) <= 0.02 for x, k in zip(end, ("north_lamp", "south_lamp", "beacon")))
if case == "north":
    assert len(tiles) == 58 and 150 <= cross["South.27"] <= 185
assert hashlib.sha256(filename.read_bytes()).hexdigest() == meta["sha256"]
# Blender's C progress logger may leave the current terminal line open.
print("\nCHECK {} active={} counts={} N45={} S45={} lamps={} max_delta={}".format(
    case, len(tiles), "/".join(map(str, counts)), cross["North.27"], cross["South.27"],
    "/".join(map(str, end)), max(offsets, default=0)), flush=True)

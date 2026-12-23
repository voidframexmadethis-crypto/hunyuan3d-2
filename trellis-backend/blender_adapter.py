"""Safe, declarative Blender batch adapter.

Only a small allow-listed scene description is accepted. The API never accepts
arbitrary Python or shell commands from the browser.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any


BLENDER_JOB_SCRIPT = r'''
import bpy, json, sys
args = sys.argv[sys.argv.index("--") + 1:]
spec_path = args[args.index("--spec") + 1]
output_path = args[args.index("--output") + 1]
with open(spec_path, "r", encoding="utf-8") as handle:
    spec = json.load(handle)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for item in spec["objects"]:
    kind = item["type"]
    location = item["location"]
    scale = item["scale"]
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    elif kind == "uv_sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.5, location=location)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.5, depth=1, location=location)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.5, radius2=0, depth=1, location=location)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, location=location)
    else:
        raise ValueError("Unsupported primitive type")
    obj = bpy.context.object
    obj.name = item["name"]
    obj.scale = scale
    obj.dimensions = obj.dimensions
    color = item["color"].lstrip("#")
    rgb = [int(color[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    mat = bpy.data.materials.new(name=item["name"] + " Material")
    mat.diffuse_color = (*rgb, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Metallic"].default_value = item["metalness"]
        bsdf.inputs["Roughness"].default_value = item["roughness"]
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = kind in ("uv_sphere", "cylinder", "cone", "torus")

bpy.ops.export_scene.gltf(filepath=output_path, export_format="GLB", export_apply=True)
'''



BLENDER_MESH_FINISH_SCRIPT = r'''
import bpy, json, sys
args = sys.argv[sys.argv.index("--") + 1:]
input_path = args[args.index("--input") + 1]
output_path = args[args.index("--output") + 1]
target_faces = int(args[args.index("--target-faces") + 1])

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=input_path)
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if not meshes:
    raise RuntimeError("Generated GLB contains no mesh objects")

for obj in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    # Apply rotation and scale while preserving imported materials and UVs.
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

total_faces = sum(len(obj.data.polygons) for obj in meshes)
if total_faces > target_faces:
    ratio = max(0.02, min(1.0, target_faces / float(total_faces)))
    for obj in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        modifier = obj.modifiers.new(name="Foundry_Game_Optimization", type="DECIMATE")
        modifier.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=modifier.name)

# Ground the asset and center its footprint around the world origin.
bpy.context.view_layer.update()
corners = [obj.matrix_world @ __import__("mathutils").Vector(corner)
           for obj in meshes for corner in obj.bound_box]
min_x = min(v.x for v in corners); max_x = max(v.x for v in corners)
min_y = min(v.y for v in corners); max_y = max(v.y for v in corners)
min_z = min(v.z for v in corners)
for obj in meshes:
    obj.location.x -= (min_x + max_x) / 2.0
    obj.location.y -= (min_y + max_y) / 2.0
    obj.location.z -= min_z
bpy.ops.export_scene.gltf(filepath=output_path, export_format="GLB", export_apply=True)
'''


def finish_generated_glb(input_path: Path, executable: str, output_dir: Path,
                         target_faces: int = 30000, timeout_seconds: int = 300) -> Path:
    """Import a generated GLB, normalize transforms/normals, reduce polygon count,
    ground and center the asset, and export a game-oriented GLB.
    """
    import uuid
    if not input_path.is_file():
        raise FileNotFoundError("Generated GLB does not exist.")
    if not 1000 <= target_faces <= 500000:
        raise ValueError("target_faces must be between 1000 and 500000.")
    output_dir.mkdir(parents=True, exist_ok=True)
    job_id = uuid.uuid4().hex
    script_path = output_dir / f"blender-finish-{job_id}.py"
    output_path = output_dir / f"foundry-game-ready-{job_id}.glb"
    script_path.write_text(BLENDER_MESH_FINISH_SCRIPT, encoding="utf-8")
    try:
        completed = subprocess.run(
            [executable, "--background", "--factory-startup", "--python",
             str(script_path), "--", "--input", str(input_path), "--output",
             str(output_path), "--target-faces", str(target_faces)],
            capture_output=True, text=True, timeout=timeout_seconds, check=False,
        )
        if completed.returncode != 0 or not output_path.is_file():
            detail = (completed.stderr or completed.stdout or "Blender did not create a finished GLB")[-4000:]
            raise RuntimeError(f"Blender mesh finishing failed: {detail}")
        return output_path
    finally:
        script_path.unlink(missing_ok=True)

def generate_primitive_assembly(spec: dict[str, Any], executable: str,
                                output_dir: Path, timeout_seconds: int = 180) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    job_id = __import__("uuid").uuid4().hex
    spec_path = output_dir / f"blender-{job_id}.json"
    script_path = output_dir / f"blender-{job_id}.py"
    output_path = output_dir / f"blender-{job_id}.glb"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    script_path.write_text(BLENDER_JOB_SCRIPT, encoding="utf-8")
    try:
        completed = subprocess.run(
            [executable, "--background", "--factory-startup", "--python",
             str(script_path), "--", "--spec", str(spec_path), "--output", str(output_path)],
            capture_output=True, text=True, timeout=timeout_seconds, check=False,
        )
        if completed.returncode != 0 or not output_path.is_file():
            detail = (completed.stderr or completed.stdout or "Blender did not create a GLB")[-4000:]
            raise RuntimeError(f"Blender job failed: {detail}")
        return output_path
    finally:
        spec_path.unlink(missing_ok=True)
        script_path.unlink(missing_ok=True)

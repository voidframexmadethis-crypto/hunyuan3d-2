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

"""Safe FreeCAD macro adapter for bounded parametric solid assemblies."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path


FREECAD_MACRO = r'''
import os, json
import FreeCAD as App
import Part
from FreeCAD import Vector

spec_path = os.environ["FOUNDRY_SPEC_PATH"]
output_path = os.environ["FOUNDRY_OUTPUT_PATH"]
with open(spec_path, "r", encoding="utf-8") as handle:
    spec = json.load(handle)

doc = App.newDocument("FoundryAssembly")
shapes = []
for item in spec["objects"]:
    x, y, z = item["location"]
    a, b, c = item["dimensions"]
    kind = item["type"]
    if kind == "box":
        shape = Part.makeBox(a, b, c, Vector(x-a/2, y-b/2, z-c/2))
    elif kind == "cylinder":
        shape = Part.makeCylinder(a, b, Vector(x, y, z-b/2))
    elif kind == "sphere":
        shape = Part.makeSphere(a, Vector(x, y, z))
    else:
        raise ValueError("Unsupported FreeCAD primitive type")
    shapes.append(shape)

compound = Part.makeCompound(shapes)
feature = doc.addObject("Part::Feature", "FoundryAssembly")
feature.Label = spec.get("project_name", "Foundry Assembly")
feature.Shape = compound
doc.recompute()
Part.export([feature], output_path)
App.closeDocument(doc.Name)
'''


def generate_freecad_assembly(spec, executable, output_dir: Path, timeout_seconds=180):
    output_dir.mkdir(parents=True, exist_ok=True)
    job_id = __import__("uuid").uuid4().hex
    spec_path = output_dir / f"freecad-{job_id}.json"
    macro_path = output_dir / f"freecad-{job_id}.FCMacro"
    output_path = output_dir / f"freecad-{job_id}.step"
    spec_path.write_text(__import__("json").dumps(spec), encoding="utf-8")
    macro_path.write_text(FREECAD_MACRO, encoding="utf-8")
    env = os.environ.copy()
    env["FOUNDRY_SPEC_PATH"] = str(spec_path)
    env["FOUNDRY_OUTPUT_PATH"] = str(output_path)
    try:
        completed = subprocess.run(
            [executable, str(macro_path)], env=env,
            capture_output=True, text=True, timeout=timeout_seconds, check=False,
        )
        if completed.returncode != 0 or not output_path.is_file():
            detail = (completed.stderr or completed.stdout or "FreeCAD did not create a STEP file")[-4000:]
            raise RuntimeError(f"FreeCAD job failed: {detail}")
        return output_path
    finally:
        spec_path.unlink(missing_ok=True)
        macro_path.unlink(missing_ok=True)

# Hunyuan3D Mobile (iPhone-first prototype)

This folder is an initial mobile web interface for the repository. It is deliberately honest about its current state: it is **not an AI inference implementation** and does not yet generate meshes.

## Current prototype
- Responsive layout sized for iPhone Safari.
- Large touch targets and safe-area spacing.
- Prompt field and accessible status messaging.
- No account, credit, subscription, or payment flow.
- No fake generation or placeholder GLB export.

## Engineering constraint
The upstream project is a Python/PyTorch inference pipeline with substantial model and runtime dependencies. A web page hosted by Freebuff cannot execute that Python pipeline directly inside iOS Safari. A truly device-only implementation requires a native iOS runtime and a validated model conversion/port (for example, investigating Core ML and Metal), plus memory, latency, and output-quality testing on the target iPhone.

Apple documents Core ML on-device inference and conversion workflows here:
- https://developer.apple.com/documentation/coreml
- https://apple.github.io/coremltools/docs-guides/source/overview-coremltools.html

## Next validation steps
1. Identify the exact Hunyuan3D shape model variant and model weights intended for the first mobile test.
2. Audit unsupported PyTorch operations and dynamic tensor shapes in the shape-generation pipeline.
3. Prototype conversion of a small component and verify numerical parity.
4. Benchmark peak memory, thermal behavior, and generation time on the actual iPhone.
5. Only after inference works, connect the prompt UI, mesh post-processing, preview, and GLB export.

Do not advertise this prototype as on-device text-to-3D until those tests pass.

## Licensing
This repository includes the upstream Tencent Hunyuan 3D 2.0 Community License Agreement. Keep the license and required notices intact. Any distribution of modified Hunyuan3D files must follow the license, including prominent notices identifying modified files and required end-user disclosures.

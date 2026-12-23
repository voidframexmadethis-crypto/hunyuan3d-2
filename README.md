# 3D Studio — Mobile-first creative production suite

This project is branded **3D Studio** and is organized around the touch-first web experience in `index.html`. The repository root is the static deployment root. The project retains upstream Hunyuan3D attribution and source materials where applicable; the current browser interface is a separate procedural studio.

## Current mobile studio

- Responsive, touch-friendly 3D scene viewport.
- Procedural roller-coaster scene builder with adjustable track parameters and original manufacturer-inspired visual presets.
- Camera ride preview with front-seat POV, train chase, aerial follow, side tracking, and orbit modes.
- One-select coaster film looks: front-row steel, wooden-coaster chase, aerial fantasy reveal, and neon side-speed run.
- Browser video recording for 15-, 30-, or 60-second individual ride takes where the browser supports canvas capture and MediaRecorder. Exports are named from the coaster and camera mode; queued Audio Studio clips can be mixed into the take where supported.
- Movie pre-production toolkit: custom genre and runtime planning, story prompt, scene/storyboard outline, cast and character notes, locations and sets, screenplay/dialogue notes, production checklist, and a downloadable production packet.
- Current 3D asset inclusion marker for production planning, plus local project save/restore of movie notes.



## Audio Studio

The main application includes a local procedural Audio Studio:

- Synthesizes original effects for monster-truck engines, turbo/acceleration, tire squeal, mechanical shifts, coaster lift chains, track rumble, wind, brakes, impacts, suspense, rain, ocean, thunder, underwater ambience, footsteps, crowd atmosphere, and ambient music pads.
- Lets visitors adjust clip duration, intensity, and pitch, preview effects, and export generated audio as WAV.
- Provides a temporary in-browser audio session for sequencing clips and exporting a combined WAV mix.
- The movie take recorder can include the queued audio session as an audio track when the browser supports audio mixing with MediaRecorder.
- Provides dialogue/narration preview using voices supplied by the current device/browser through the Web Speech API. Voice availability varies by device. This voice preview is not a downloadable voice file in the current build.
- Audio settings and voice text are included in local project save/restore. Generated audio session buffers are temporary for the current page session; export the WAV files to keep them.

**No audio uploads or remote generation service are required for these built-in synthesized effects.** Local procedural generation has no per-clip credit meter, but practical clip length, memory, CPU, and storage are limited by the visitor's device. These are synthesized sound designs, not sampled real-world recordings or a library of licensed commercial sound effects. The built-in music pad is a simple synthesized ambience, not a complete song composer.

## Automatic Foley and Cinematic Sound Director

The AutoSound Director now does more than write a cue sheet. It can analyze production prompts and screenplay notes, identify likely sound events, synthesize matching original Foley-style effects locally, and queue the generated clips into the audio session for preview and WAV export.

Current local synthesized categories include:

- Monster-truck and car engine beds, acceleration/turbo sweeps, tire friction, gear changes
- Metal crush/deformation, cinematic impacts, glass-like shatter and debris textures
- Cinematic explosion-style booms, fast movement whooshes, risers and transition sweeps
- Superhero/fantasy energy charges, sci-fi pulses, robot mechanisms and stylized creature growls
- Fire crackle, doors, footsteps, crowd-like ambience, roller-coaster mechanics, rain, ocean, thunder, underwater ambience, wind, suspense and tonal ambient music sketches

The director maps detected scene cues to the local sound synthesizer and creates multiple clips automatically. When screenplay dialogue lines are detected, the same action also invokes the neural character voice renderer and adds its generated dialogue track to the session when synthesis succeeds. Generated clips are temporary in browser memory until the user exports the session WAV. Scene analysis is currently keyword/rule-based automation, not a separate large language model. They are original procedural sound-design effects, **not authentic field recordings, licensed recordings, or neural text-to-audio model outputs**. The crowd and creature sounds are stylized synthetic textures, not realistic human or animal performances. The ambient music preset is a tonal sketch, not a complete film score.

### Neural character dialogue

The separate Neural Character Voice Engine uses the KittenTTS ONNX model through Transformers.js for browser inference. It reads screenplay dialogue formatted as `CHARACTER NAME: spoken words`, assigns a stable built-in speaker identity per role, and generates a WAV dialogue track for preview, download, or addition to the local movie audio session. First-run model/runtime assets require internet access; later use may benefit from browser caching. The model supports WebGPU/WASM, but iPhone Safari performance and compatibility still require device testing. This is synthesized speech, not actor recordings.

### Not yet implemented

A full neural text-to-audio engine for realistic, prompt-conditioned sound effects and complete original music is not yet integrated. Stable Audio 3 Small has a browser-oriented ONNX export, but its current quantized bundle is about 640 MB and a published single-threaded WASM benchmark reports roughly 60–120 seconds to generate a 10-second clip on an M-series Mac; that is not a sensible default for an iPhone-first studio. See the model card and its license files before any later integration. Lip-sync, automatic sound-to-animation alignment, full film editing/compositing and long-form one-click movie rendering are also not complete.

## Neural Character Voice Engine

The AutoSound Director now has an experimental **on-device neural dialogue renderer**:

- Uses the 15-million-parameter KittenTTS Nano v0.8 ONNX model through Transformers.js in the browser. The model card documents browser WebGPU/WASM support, eight built-in voices, 24 kHz output, and Apache-2.0 model licensing.
- First use downloads the browser runtime and model assets (the FP32 ONNX file is about 56.8 MB). The browser can cache model assets for later use. A first download requires internet access; generation itself runs locally after the model loads.
- Reads screenplay lines formatted as `CHARACTER NAME: spoken words`, assigns a stable built-in voice to each detected character, synthesizes the lines, and joins them into a WAV dialogue track.
- Lets the user preview/download the dialogue track or add it to the local audio session. The existing compatible short-take recorder can include that session audio.
- No speech API key, account, subscription, per-generation credit meter, or user-managed audio uploads are required.

**Experimental compatibility note:** This is a browser integration, not a verified iPhone certification. iPhone Safari may select WebGPU when available or WASM otherwise; memory, thermal limits, browser support, and first-download reliability must be tested on the actual device. The model is English-only. These are synthesized character voices, not real actor recordings. The voice engine renders existing screenplay dialogue; it does not independently write a screenplay.

The separate Stable Audio Open Small on-device sound-effects model is not integrated yet. It has a mobile-CPU deployment path, but that does not by itself provide a ready-to-use Safari/WebAssembly runtime. Do not describe automatic AI-generated sound effects, music, lip-sync, or full movie assembly as active until those are implemented and tested.

## Movie production scope at launch

The Movie & Cinematic Studio and Production Toolkit are included in the main application and are not hidden behind a feature flag. They provide a practical pre-production workspace and exportable production packet. The browser can also capture short individual viewport takes on compatible browsers.

This is **not yet a finished-film renderer**: AI-generated footage, automatic 3D asset compositing, character animation/rigging, voice acting, music generation, multi-shot editing, and automatic long-form film assembly are not implemented. Three-hour runtimes are planning targets only; they do not mean a three-hour movie can be rendered in this browser. These capabilities require separate media-generation and editing systems and device/service testing.

## Credits and owner access — not active yet

The intended product policy is permanent free access for the project owner and a transparent credit balance for other users. The current static prototype has no sign-in, verified owner identity, payment processor, credit ledger, or server-side generation meter. **No credits are charged today.** Do not advertise paid credit charging as active until a secure service is implemented and tested. The owner-free entitlement must be verified server-side; a client-side flag or browser-stored owner setting is not secure. Any credit price must be shown before a paid generation is submitted.


## Product architecture and fair-use policy

The long-term product direction is to build first-party creative engines inside this repository rather than make the core experience dependent on metered third-party video-generation APIs.

- **First-party local video engine (planned expansion):** use the existing Three.js scene, procedural assets, camera system, animation timeline, local sound engine, and browser media capture to assemble original 3D scenes and short videos on the visitor's device. This avoids per-render provider charges, but performance, render duration, memory, battery, and browser codec support remain device-limited.
- **Free Intro & Outro Maker (implemented):** creates animated 16:9 title reveals and outro fades with selectable visual styles, title/subtitle text, and 5–12 second durations. Preview and video export are rendered locally with Canvas 2D and browser `MediaRecorder`/`captureStream` when supported. Export format depends on the browser (WebM or MP4 where available). This is a motion-graphics tool, not neural text-to-video or a 3D logo renderer. It uses no hosted generation API and consumes no credits. Device performance, browser codec support, memory, and battery remain practical limits.
- **Credits:** the intended paid-credit system applies only to explicitly metered hosted compute or future paid services. Core local tools and the basic Intro Maker should not consume credits. Credit balances, purchases, refunds, generation authorization, and the owner's permanent no-deduction entitlement require a secure server-side ledger and verified identity. None of that payment/credit infrastructure is active in the current static prototype.
- **Owner entitlement:** permanent free-owner access must be enforced server-side, never through a public JavaScript flag, local storage value, or editable browser setting. The owner identity must be verified without exposing a secret in the client.
- **AI/search discovery:** the website can publish accurate metadata, structured SoftwareApplication data, documentation, feature descriptions, and crawlable pages to help search engines and AI assistants understand what the software does. This does not train or modify ChatGPT or guarantee recommendations. External AI systems decide independently what they index and recommend.
- **No false claims:** do not describe the current procedural generator as a neural text-to-3D model, the current short-take recorder as a complete AI film generator, or planned capabilities as already available. A locally rendered 3D video engine is different from unlimited neural text-to-video generation; the latter requires substantial compute and cannot be promised free without an actual sustainable local model/runtime.

## Playable Game Starter Maker

The Game Creation workspace now includes a local HTML5 starter-game builder. It generates a self-contained 2D arcade starter with a playable canvas preview, title customization, selectable world palettes and difficulty, touch controls, keyboard controls, scoring, restart, and standalone HTML export. The preview and exported game run in the visitor's browser; no hosted game-generation API, account, cloud project storage, or per-generation credit is required.

This is a starter-game template generator, not a full natural-language game-generation engine. It does not yet create advanced 3D gameplay, custom physics, online multiplayer, backend services, or store-ready native mobile packages. The selected game template currently adjusts the starter's movement style; further genre-specific mechanics and asset generation are planned separately.

## Free Intro & Outro Maker

The application includes a local title-animation tool. Users can customize a main title, subtitle, visual style, and duration; preview the animation; switch between intro reveal and outro fade; and export a short video where the browser supports canvas capture and MediaRecorder. The tool renders on the visitor's device and does not call a hosted video service. It currently produces 2D motion graphics, not neural text-to-video or 3D logo animation. Export format and compatibility vary by browser.

## Launch readiness

A static preview deployment is appropriate for device testing. Before announcing a public production launch, test the deployed page on real iPhone Safari and desktop browsers, verify every generator category, GLB export/import in an independent viewer, IndexedDB save/load/backup/restore, movie production packet download, generated WAV playback/export and mixdown, device voice preview, and video recording with an audio-session track on supported browsers. Confirm hosting headers, CDN imports, licensing/attribution, and accessibility. The source has not been certified by a live end-to-end iPhone test.

## Important implementation status

The current browser studio builds procedural Three.js coaster geometry. It does **not** yet run Hunyuan3D neural inference on the iPhone. The original Hunyuan3D model pipeline remains in this repository for future adaptation; native on-device inference is a separate engineering milestone and must be validated on supported iPhone hardware.

The legacy Gradio web UI and Blender add-on have been removed from this fork to keep the project focused on the mobile studio. Core model code, model configuration, API implementation, assets, and license notices are retained.

## Device-local project storage (no cloud project storage)

The mobile studio now includes a separate Game Creation Prompt workspace and a local project library.

- Project settings, prompts, storyboard text, and scene parameters are saved in the browser's **IndexedDB** database on the current device.
- Saving, loading, and deleting a project are local browser operations. They do not send project data to Vercel, Cloudflare, or an application server.
- The app requests persistent browser storage when the browser supports the Storage API. This is best-effort: browsers and users can still clear site data, and storage can be evicted in some circumstances.
- Use **Export backup** to download a portable JSON copy, and **Import backup** to restore it on this or another device.
- This is device/browser-specific storage, not cloud sync. A saved project on an iPhone will not automatically appear on another device.
- The game prompt is a separate design workspace. It saves with the project, but a complete game-generation engine is still a future development stage.

The app does not need a project database, user accounts, R2, KV, D1, Firebase, or a server-side project-storage API.

**Bandwidth distinction:** Local project saves and loads do not consume hosting bandwidth. The deployed website itself still has to deliver its HTML, scripts, styles, and assets to visitors. A static deployment avoids server-side project uploads and database traffic; it cannot eliminate the bandwidth required to load the website.

## Deployment

For Cloudflare Pages, use the dedicated `public/` output folder rather than deploying the entire research repository. It contains the standalone browser app at `public/index.html`; the current app has no relative asset-file dependencies. Set the Pages project root to `/`, build command to `sh scripts/build-cloudflare-pages.sh`, and build output directory to `public`. The build script copies the root `index.html` into the generated output folder, so the app has one canonical source file and the research/model files stay out of the Pages upload. This excludes the repository's large research PDF, demo GIFs, Python model source, and sample assets from the website upload. The repository itself is about 82 MB, while the app entry page is about 152 KB. No Workers, database, or storage bucket are required for the browser-only project library. Vercel can also serve the static output folder; local project saves do not need server functions or storage. The Python model files are not executed by a static deployment.

---

[中文阅读](README_zh_cn.md)
[日本語で読む](README_ja_jp.md)

<p align="center"> 
  <img src="https://github.com/user-attachments/assets/efb402a1-0b09-41e0-a6cb-259d442e76aa">

</p>

<div align="center">
  <a href=https://3d.hunyuan.tencent.com target="_blank"><img src=https://img.shields.io/badge/Official%20Site-333399.svg?logo=homepage height=22px></a>
  <a href=https://huggingface.co/spaces/tencent/Hunyuan3D-2  target="_blank"><img src=https://img.shields.io/badge/%F0%9F%A4%97%20Demo-276cb4.svg height=22px></a>
  <a href=https://huggingface.co/tencent/Hunyuan3D-2 target="_blank"><img src=https://img.shields.io/badge/%F0%9F%A4%97%20Models-d96902.svg height=22px></a>
  <a href=https://3d-models.hunyuan.tencent.com/ target="_blank"><img src= https://img.shields.io/badge/Page-bb8a2e.svg?logo=github height=22px></a>
  <a href=https://discord.gg/dNBrdrGGMa target="_blank"><img src= https://img.shields.io/badge/Discord-white.svg?logo=discord height=22px></a>
  <a href=https://arxiv.org/abs/2501.12202 target="_blank"><img src=https://img.shields.io/badge/Report-b5212f.svg?logo=arxiv height=22px></a>
  <a href=https://x.com/TencentHunyuan target="_blank"><img src=https://img.shields.io/badge/Hunyuan-black.svg?logo=x height=22px></a>
 <a href="#community-resources" target="_blank"><img src=https://img.shields.io/badge/Community-lavender.svg?logo=homeassistantcommunitystore height=22px></a>
</div>

[//]: # (  <a href=# target="_blank"><img src=https://img.shields.io/badge/Report-b5212f.svg?logo=arxiv height=22px></a>)

[//]: # (  <a href=# target="_blank"><img src= https://img.shields.io/badge/Colab-8f2628.svg?logo=googlecolab height=22px></a>)

[//]: # (  <a href="#"><img alt="PyPI - Downloads" src="https://img.shields.io/pypi/v/mulankit?logo=pypi"  height=22px></a>)

<br>

<p align="center">
“ Living out everyone’s imagination on creating and manipulating 3D assets.”
</p>

https://github.com/user-attachments/assets/a2cbc5b8-be22-49d7-b1c3-7aa2b20ba460


## 🔥 News

- July 26, 2025: 🤗 We release the first open-source, simulation-capable, immersive 3D world generation model, [HunyuanWorld-1.0](https://github.com/Tencent-Hunyuan/HunyuanWorld-1.0)!
- June 23, 2025: 📄 Release the system technical report of [Hunyuan3D 2.5](https://arxiv.org/abs/2506.16504).
- June 13, 2025: 🤗 Release [Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1), fully open-sourced with new PBR model, VAE encoder, and all training code. 
- Apr 1, 2025: 🤗 Release turbo paint model [Hunyuan3D-Paint-v2-0-Turbo](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-paint-v2-0-turbo), and multiview texture generation pipeline, try it [here](examples/fast_texture_gen_multiview.py)! Stay tuned for our new texture generation model [RomanTex](https://github.com/oakshy/RomanTex) and PBR material generation [MaterialMVP](https://github.com/ZebinHe/MaterialMVP/)! 
- Mar 19, 2025: 🤗 Release turbo model [Hunyuan3D-2-Turbo](https://huggingface.co/tencent/Hunyuan3D-2/), [Hunyuan3D-2mini-Turbo](https://huggingface.co/tencent/Hunyuan3D-2mini/) and [FlashVDM](https://github.com/Tencent/FlashVDM).
- Mar 18, 2025: 🤗 Release multiview shape model [Hunyuan3D-2mv](https://huggingface.co/tencent/Hunyuan3D-2mv) and 0.6B
  shape model [Hunyuan3D-2mini](https://huggingface.co/tencent/Hunyuan3D-2mini).
- Feb 14, 2025: 🛠️ Release texture enhancement module, please obtain high-definition textures
  via [here](minimal_demo.py)!
- Feb 3, 2025: 🐎
  Release [Hunyuan3D-DiT-v2-0-Fast](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-dit-v2-0-fast), our
  guidance distillation model that could half the dit inference time, see [here](minimal_demo.py) for usage.
- Jan 23, 2025: 💬 We thank community members for
  creating [Windows installation tool](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable), ComfyUI support
  with [ComfyUI-Hunyuan3DWrapper](https://github.com/kijai/ComfyUI-Hunyuan3DWrapper)
  and [ComfyUI-3D-Pack](https://github.com/MrForExample/ComfyUI-3D-Pack) and other
  awesome [extensions](#community-resources).
- Jan 21, 2025: 💬 Enjoy exciting 3D generation on our website [Hunyuan3D Studio](https://3d.hunyuan.tencent.com)!
- Jan 21, 2025: 🤗 Release inference code and pretrained models
  of [Hunyuan3D 2.0](https://huggingface.co/tencent/Hunyuan3D-2). Please give it a try
  via [huggingface space](https://huggingface.co/spaces/tencent/Hunyuan3D-2) and
  our [official site](https://3d.hunyuan.tencent.com)!

> Join our **[Wechat](#)** and **[Discord](https://discord.gg/dNBrdrGGMa)** group to discuss and find help from us.

| Wechat Group                                     | Xiaohongshu                                           | X                                           | Discord                                           |
|--------------------------------------------------|-------------------------------------------------------|---------------------------------------------|---------------------------------------------------|
| <img src="assets/qrcode/wechat.png"  height=140> | <img src="assets/qrcode/xiaohongshu.png"  height=140> | <img src="assets/qrcode/x.png"  height=140> | <img src="assets/qrcode/discord.png"  height=140> |        




## **Abstract**

We present Hunyuan3D 2.0, an advanced large-scale 3D synthesis system for generating high-resolution textured 3D assets.
This system includes two foundation components: a large-scale shape generation model - Hunyuan3D-DiT, and a large-scale
texture synthesis model - Hunyuan3D-Paint.
The shape generative model, built on a scalable flow-based diffusion transformer, aims to create geometry that properly
aligns with a given condition image, laying a solid foundation for downstream applications.
The texture synthesis model, benefiting from strong geometric and diffusion priors, produces high-resolution and vibrant
texture maps for either generated or hand-crafted meshes.
Furthermore, we build Hunyuan3D-Studio - a versatile, user-friendly production platform that simplifies the re-creation
process of 3D assets. It allows both professional and amateur users to manipulate or even animate their meshes
efficiently.
We systematically evaluate our models, showing that Hunyuan3D 2.0 outperforms previous state-of-the-art models,
including the open-source models and closed-source models in geometry details, condition alignment, texture quality, and
e.t.c.



<p align="center">
  <img src="assets/images/system.jpg">
</p>

## ☯️ **Hunyuan3D 2.0**

### Architecture

Hunyuan3D 2.0 features a two-stage generation pipeline, starting with the creation of a bare mesh, followed by the
synthesis of a texture map for that mesh. This strategy is effective for decoupling the difficulties of shape and
texture generation and also provides flexibility for texturing either generated or handcrafted meshes.

<p align="left">
  <img src="assets/images/arch.jpg">
</p>

### Performance

We have evaluated Hunyuan3D 2.0 with other open-source as well as close-source 3d-generation methods.
The numerical results indicate that Hunyuan3D 2.0 surpasses all baselines in the quality of generated textured 3D assets
and the condition following ability.

| Model                   | CMMD(⬇)   | FID_CLIP(⬇) | FID(⬇)      | CLIP-score(⬆) |
|-------------------------|-----------|-------------|-------------|---------------|
| Top Open-source Model1  | 3.591     | 54.639      | 289.287     | 0.787         |
| Top Close-source Model1 | 3.600     | 55.866      | 305.922     | 0.779         |
| Top Close-source Model2 | 3.368     | 49.744      | 294.628     | 0.806         |
| Top Close-source Model3 | 3.218     | 51.574      | 295.691     | 0.799         |
| Hunyuan3D 2.0           | **3.193** | **49.165**  | **282.429** | **0.809**     |

Generation results of Hunyuan3D 2.0:
<p align="left">
  <img src="assets/images/e2e-1.gif"  height=250>
  <img src="assets/images/e2e-2.gif"  height=250>
</p>

## 🎁 Models Zoo

It takes 6 GB VRAM for shape generation and 16 GB for shape and texture generation in total.

Hunyuan3D-2-1 Series

| Model                | Description                   | Date       | Size | Huggingface                                                                             |
|----------------------|-------------------------------|------------|------|-----------------------------------------------------------------------------------------|
| Hunyuan3D-DiT-v2-1   | Mini Image to Shape Model     | 2025-06-13 | 3.0B | [Download](https://huggingface.co/tencent/Hunyuan3D-2.1/tree/main/hunyuan3d-dit-v2-1)   |
| Hunyuan3D-Paint-v2-1 | Texture Generation Model    | 2025-06-13 | 1.3B | [Download](https://huggingface.co/tencent/Hunyuan3D-2.1/tree/main/hunyuan3d-paintpbr-v2-1) |

Hunyuan3D-2mini Series

| Model                       | Description                   | Date       | Size | Huggingface                                                                                      |
|-----------------------------|-------------------------------|------------|------|--------------------------------------------------------------------------------------------------|
| Hunyuan3D-DiT-v2-mini-Turbo | Step Distillation Version     | 2025-03-19 | 0.6B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mini/tree/main/hunyuan3d-dit-v2-mini-turbo) |
| Hunyuan3D-DiT-v2-mini-Fast  | Guidance Distillation Version | 2025-03-18 | 0.6B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mini/tree/main/hunyuan3d-dit-v2-mini-fast)  |
| Hunyuan3D-DiT-v2-mini       | Mini Image to Shape Model     | 2025-03-18 | 0.6B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mini/tree/main/hunyuan3d-dit-v2-mini)       |


Hunyuan3D-2mv Series

| Model                     | Description                    | Date       | Size | Huggingface                                                                                  |
|---------------------------|--------------------------------|------------|------|----------------------------------------------------------------------------------------------| 
| Hunyuan3D-DiT-v2-mv-Turbo | Step Distillation Version      | 2025-03-19 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mv/tree/main/hunyuan3d-dit-v2-mv-turbo) |
| Hunyuan3D-DiT-v2-mv-Fast  | Guidance Distillation Version  | 2025-03-18 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mv/tree/main/hunyuan3d-dit-v2-mv-fast)  |
| Hunyuan3D-DiT-v2-mv       | Multiview Image to Shape Model | 2025-03-18 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2mv/tree/main/hunyuan3d-dit-v2-mv)       |

Hunyuan3D-2 Series

| Model                      | Description                 | Date       | Size | Huggingface                                                                               |
|----------------------------|-----------------------------|------------|------|-------------------------------------------------------------------------------------------| 
| Hunyuan3D-DiT-v2-0-Turbo   | Step Distillation Model     | 2025-03-19 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-dit-v2-0-turbo)   |
| Hunyuan3D-DiT-v2-0-Fast    | Guidance Distillation Model | 2025-02-03 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-dit-v2-0-fast)    |
| Hunyuan3D-DiT-v2-0         | Image to Shape Model        | 2025-01-21 | 1.1B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-dit-v2-0)         |
| Hunyuan3D-Paint-v2-0       | Texture Generation Model    | 2025-01-21 | 1.3B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-paint-v2-0)       |
| Hunyuan3D-Paint-v2-0-Turbo | Distillation Texure Model   | 2025-04-01 | 1.3B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-paint-v2-0-turbo) |
| Hunyuan3D-Delight-v2-0     | Image Delight Model         | 2025-01-21 | 1.3B | [Download](https://huggingface.co/tencent/Hunyuan3D-2/tree/main/hunyuan3d-delight-v2-0)     | 

## Mobile Studio

The repository-root `index.html` is the mobile-first web entry point and can be deployed as a static site on Cloudflare Pages or Vercel.

### Universal 3D modeling generator

The primary mobile workspace is now a shared prompt-driven 3D modeling studio. A single prompt is classified into a modeling category, with an optional manual category override:

- **Vehicles:** procedural car and monster-truck assemblies with chassis, cabin, windows, wheels, hubs, bumpers, lights, and optional snake-themed body details.
- **Characters and creatures:** procedural creature bodies, heads, limbs, eyes, segmented snakes, and dragon wings.
- **Buildings and structures:** procedural houses/towers/castles with floors, windows, roofs, doors, and structural masses.
- **Environments:** procedural ground, terrain forms, trees, water, and simple city blocks.
- **Objects and props:** procedural primitive assemblies, including gears, furniture, plants, and generic designed objects.
- **Roller coasters:** the existing specialized track, inversion, support, and manufacturer-inspired visual builder remains available as a dedicated modeling category.

The model detail slider adjusts procedural mesh complexity. Generated models share the same Three.js scene and can be exported as GLB. The renderer uses a capped device pixel ratio to reduce GPU load on mobile devices. Project saves retain the model prompt, category selection, and detail setting in local IndexedDB; loading a saved project rebuilds the matching model category.

**Important generation boundary:** these are editable, browser-generated procedural meshes assembled from Three.js primitives and shapes. Prompt interpretation uses local keyword/category rules. This is a real 3D mesh-building prototype, but it is not yet neural text-to-3D inference, does not understand every arbitrary description semantically, and does not yet produce production-grade sculpted topology or automatically UV-texture every generated asset. Hunyuan3D model inference remains disconnected from the static iPhone site.

### Current browser features

- Touch-friendly Three.js 3D viewport.
- Shared prompt-driven procedural 3D model generator for vehicles, creatures, buildings, environments, props and roller coasters.
- Adjustable mesh detail, category override, camera framing and shared GLB export.
- Procedural roller-coaster scene builder and adjustable ride parameters.
- Camera ride preview.
- GLB scene export and snapshot export.
- Browser video recording when supported by the device browser.

### Movie & Cinematic Studio

- Movie genre planning includes Minecraft-style block-world, live-action, 3D animation, fantasy, science fiction, action, documentary, and theme-park cinematic concepts.
- Storyboard runtime choices range from 5 minutes to 3 hours; scene outlines can be saved as text.
- An explicit opt-in marks whether the current 3D creation is intended for the movie production plan. Actual model compositing into rendered scenes is a future feature.
- The Movie Shot Recorder captures the current 3D viewport into named, separate takes of up to 60 seconds. Each take is held in temporary page memory and can be previewed or removed.
- The local Movie Shot Editor sequentially assembles the recorded takes into one downloadable MP4 or WebM file when the browser supports the selected format. Audio already present in each take is carried through the assembly where browser media playback/capture permits it.
- Movie exports are user-controlled downloads to the device. The studio has no YouTube API, publishing connection, or automatic upload workflow; users publish exported files themselves.
- Roller coaster video recording remains a separate workflow with its own camera presets and ride-take controls.

**Prototype limitation:** This is a local viewport recorder and straight-cut clip assembler, not an AI feature-film renderer or nonlinear editor. The movie recorder captures the current 3D viewport; it does not yet generate screenplay scenes, automatically stage actors, animate characters, composite assets, add transitions/titles, or create lip-sync. The storyboard remains a production plan, not rendered footage. Clips are held in memory until export and are not automatically restored after closing or refreshing the page. Long-form rendering and multi-hour projects are not guaranteed; device memory, storage, browser codec support, and iPhone background limits apply. Test on the target iPhone/browser before relying on a production export.


### Master feature roadmap

The [500-feature master roadmap](FEATURE_ROADMAP_500.md) is a proposed development inventory, not a list of completed capabilities. It covers custom prompting, world and asset creation, characters, vehicles, animation, cinematography, long-form filmmaking, audio, editing, interactive scenes, exports, mobile accessibility, and production workflows.


### AI generation status

The current mobile page creates procedural Three.js meshes for several model categories and specialized coaster geometry. It does not yet execute Hunyuan3D neural inference on iPhone. The original model-generation source and supporting assets remain in the repository for future work on an iPhone-compatible inference path. Do not interpret a successful static-site deployment as proof that the Hunyuan model runs on-device.

### Vercel deployment

Deploy the repository root as a static site, with `index.html` as the entry page. The Python model pipeline is source code only in this static deployment; Vercel static hosting does not execute it.

### Retained source

Core Hunyuan3D model code, configuration, API implementation, examples, assets, and licensing notices are retained. The legacy Gradio interface and Blender desktop add-on have been removed from this fork.

## 📑 Open-Source Plan

- [x] Inference Code
- [x] Model Checkpoints
- [x] Technical Report
- [x] ComfyUI
- [x] Finetuning
- [ ] TensorRT Version

## 🔗 BibTeX

If you found this repository helpful, please cite our reports:

```bibtex
@misc{lai2025hunyuan3d25highfidelity3d,
      title={Hunyuan3D 2.5: Towards High-Fidelity 3D Assets Generation with Ultimate Details}, 
      author={Tencent Hunyuan3D Team},
      year={2025},
      eprint={2506.16504},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2506.16504}, 
}

@misc{hunyuan3d22025tencent,
    title={Hunyuan3D 2.0: Scaling Diffusion Models for High Resolution Textured 3D Assets Generation},
    author={Tencent Hunyuan3D Team},
    year={2025},
    eprint={2501.12202},
    archivePrefix={arXiv},
    primaryClass={cs.CV}
}

@misc{yang2024hunyuan3d,
    title={Hunyuan3D 1.0: A Unified Framework for Text-to-3D and Image-to-3D Generation},
    author={Tencent Hunyuan3D Team},
    year={2024},
    eprint={2411.02293},
    archivePrefix={arXiv},
    primaryClass={cs.CV}
}
```

## Community Resources

Thanks for the contributions of community members, here we have these great extensions of Hunyuan3D 2.0:

- [ComfyUI-3D-Pack](https://github.com/MrForExample/ComfyUI-3D-Pack)
- [ComfyUI-Hunyuan3DWrapper](https://github.com/kijai/ComfyUI-Hunyuan3DWrapper)
- [Hunyuan3D-2-for-windows](https://github.com/sdbds/Hunyuan3D-2-for-windows)
- [📦 A bundle for running on Windows | 整合包](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable)
- [Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP)
- [Kaggle Notebook](https://github.com/darkon12/Hunyuan3D-2GP_Kaggle)

## Acknowledgements

We would like to thank the contributors to
the [Trellis](https://github.com/microsoft/TRELLIS),  [DINOv2](https://github.com/facebookresearch/dinov2), [Stable Diffusion](https://github.com/Stability-AI/stablediffusion), [FLUX](https://github.com/black-forest-labs/flux), [diffusers](https://github.com/huggingface/diffusers), [HuggingFace](https://huggingface.co), [CraftsMan3D](https://github.com/wyysf-98/CraftsMan3D),
and [Michelangelo](https://github.com/NeuralCarver/Michelangelo/tree/main) repositories, for their open research and
exploration.

## Star History

<a href="https://star-history.com/#Tencent/Hunyuan3D-2&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Tencent/Hunyuan3D-2&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=Tencent/Hunyuan3D-2&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=Tencent/Hunyuan3D-2&type=Date" />
 </picture>
</a>


### Automatic sound-design director

- AutoSound Director analyzes the movie concept, screenplay, cast notes, 3D model prompt and game prompt to infer likely sound events automatically.
- It identifies monster-truck engines, acceleration, car crushing, tire contact, jumps and landings, roller-coaster mechanics, human dialogue, crowd reactions, footsteps, doors, weather, water, location ambience and music.
- Screenplay lines formatted as CHARACTER NAME: spoken words are recognized as speaking roles and included in the cue sheet for future voice generation and consistent character identity.
- Cue sheets can be exported and are retained in local project saves.
- Important boundary: this feature currently produces an automatic cue plan, not finished audio. It does not pretend oscillator tones are real recordings or neural voices. Final production-quality audio still needs licensed recorded sound assets and/or a real neural speech and sound-generation backend. The local procedural Audio Studio remains a separate experimental tool and is not represented as authentic production audio.

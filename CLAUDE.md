# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ComfyUI-Chandra-OCR-2 is a custom node pack for ComfyUI that integrates the [Chandra-OCR-2](https://huggingface.co/datalab-to/chandra-ocr-2) model — a state-of-the-art OCR model supporting 90+ languages that outputs structured markdown, HTML, or JSON while preserving layout information.

GGUF quantized models are hosted at `Makadi86/chandra-ocr-2-GGUF` on HuggingFace. Default model: `chandra-ocr-2.Q8_0.gguf` (5.16 GB).

## Node Specification

**Single node** with:
- **Input:** image
- **Embedded inputs:** model picker (dropdown of GGUF variants), prompt (string, default empty), output format (dropdown: markdown/HTML/JSON)
- **Output:** text (extracted OCR result)

## Architecture

This project targets **ComfyUI Nodes 2.0 (V3 API)** using `io.ComfyNode` with `define_schema()` and `execute()`. See `.claude/skills/comfy_custom_node/SKILL.md` for the V3 API reference and patterns.

**Critical V3 rule:** If `NODE_CLASS_MAPPINGS` is present in `__init__.py`, `comfy_entrypoint` is never called (ComfyUI uses `elif`). Do not mix both registration systems.

## Model Integration

**Active path: HuggingFace transformers + safetensors.** The node loads `datalab-to/chandra-ocr-2` via `AutoModelForImageTextToText` with `device_map="auto"` and runs inference through `chandra.model.hf.generate_hf`, which handles chandra's internal prompt templating (`prompt_type="ocr_layout"`). Output is parsed with `chandra.output.parse_markdown` / `parse_chunks`.

Why not GGUF: the GGUF quants at `Makadi86/chandra-ocr-2-GGUF` use architecture `qwen35`, which isn't in `transformers.integrations.ggml.GGUF_CONFIG_MAPPING` (broken as of transformers 5.5.4). The llama-cpp-python route works in principle (via `Qwen25VLChatHandler`) but its prebuilt wheels lag behind new CUDA releases and require exactly reproducing chandra's system prompt by hand. Revisit GGUF only if transformers adds `qwen35` support, at which point the switch is one `gguf_file=` kwarg in `from_pretrained`.

Key dependencies: `transformers`, `chandra-ocr` (the `chandra` package), `accelerate` (for `device_map="auto"`), `torch`, `Pillow`. Chandra's sub-deps are installed by `_ensure_deps` since `chandra-ocr[hf]` is installed with `--no-deps` to protect ComfyUI's torch/transformers.

## Development

ComfyUI custom nodes have no standalone test harness. To test:
1. Ensure this directory is under ComfyUI's `custom_nodes/` folder
2. Start ComfyUI (`python main.py` from the ComfyUI root)
3. files will be downloaded from huggingface to `ComfyUI/custom_nodes/ComfyUI-Chandra-OCR-2/models/` folder

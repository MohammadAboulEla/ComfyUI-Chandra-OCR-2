import json
import os

import numpy as np
import torch
from PIL import Image

from comfy_api.latest import io


MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_REPO = "datalab-to/chandra-ocr-2"

OUTPUT_FORMATS = ["markdown", "html", "json"]


class ChandraOCR2(io.ComfyNode):

    _model = None

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="ChandraOCR2",
            display_name="Chandra OCR 2",
            category="Chandra",
            description="OCR with structured output (markdown/HTML/JSON) preserving layout. Supports 90+ languages.",
            inputs=[
                io.Image.Input("image"),
                io.String.Input("prompt", default="", multiline=True, optional=True),
                io.Combo.Input("output_format", options=OUTPUT_FORMATS, default="markdown"),
            ],
            outputs=[
                io.String.Output(display_name="text"),
            ],
            is_output_node=True,
        )

    @classmethod
    def _ensure_deps(cls):
        """Install chandra-ocr if missing.

        All other deps live in requirements.txt and are installed by ComfyUI
        Manager / the user's initial setup. chandra-ocr is handled here because
        it needs --no-deps to avoid overwriting ComfyUI's torch/transformers.
        """
        import importlib

        try:
            importlib.import_module("chandra")
            return
        except ImportError:
            pass

        import subprocess
        import sys

        print("[ChandraOCR2] Installing chandra-ocr (without deps to protect torch/transformers)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "chandra-ocr[hf]", "--no-deps"])
        print("[ChandraOCR2] chandra-ocr installed.")

    @classmethod
    def _load_model(cls):
        if cls._model is not None:
            return cls._model

        from transformers import AutoModelForImageTextToText, AutoProcessor

        os.makedirs(MODELS_DIR, exist_ok=True)

        print(f"[ChandraOCR2] Loading model from {MODEL_REPO}...")
        model = AutoModelForImageTextToText.from_pretrained(
            MODEL_REPO,
            dtype=torch.bfloat16,
            device_map="auto",
            cache_dir=MODELS_DIR,
        )
        model.eval()
        model.processor = AutoProcessor.from_pretrained(
            MODEL_REPO,
            cache_dir=MODELS_DIR,
        )
        model.processor.tokenizer.padding_side = "left"
        print("[ChandraOCR2] Model loaded.")

        cls._model = model
        return model

    @classmethod
    def execute(cls, image, output_format, prompt=None) -> io.NodeOutput:
        cls._ensure_deps()

        from chandra.model.hf import generate_hf
        from chandra.model.schema import BatchInputItem
        from chandra.output import parse_markdown

        # ComfyUI image tensor [B, H, W, C] float32 [0,1] → PIL
        img_tensor = image[0]
        img_np = (img_tensor.cpu().numpy() * 255).astype(np.uint8)
        pil_image = Image.fromarray(img_np)

        loaded_model = cls._load_model()

        batch_kwargs = {"image": pil_image, "prompt_type": "ocr_layout"}
        if prompt and prompt.strip():
            batch_kwargs["prompt"] = prompt.strip()

        batch = [BatchInputItem(**batch_kwargs)]
        result = generate_hf(batch, loaded_model)[0]

        if output_format == "markdown":
            text = parse_markdown(result.raw)
        elif output_format == "html":
            text = result.raw
        else:
            from chandra.output import parse_chunks

            chunks = parse_chunks(result.raw)
            text = json.dumps(chunks, indent=2, ensure_ascii=False)

        return io.NodeOutput(text)

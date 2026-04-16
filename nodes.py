import json
import os

import numpy as np
import torch
from PIL import Image

from comfy_api.latest import io


MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

MODEL_OPTIONS = {
    "Q8_0 (5.16 GB)": "Makadi86/chandra-ocr-2-GGUF-backup/chandra-ocr-2.Q8_0.gguf",
    "F16 (9.7 GB)": "Makadi86/chandra-ocr-2-GGUF-backup/chandra-ocr-2.F16.gguf",
}
MODEL_NAMES = list(MODEL_OPTIONS.keys())

OUTPUT_FORMATS = ["markdown", "html", "json"]


class ChandraOCR2(io.ComfyNode):

    _model = None
    _model_name = None

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="ChandraOCR2",
            display_name="Chandra OCR 2",
            category="Chandra",
            description="OCR with structured output (markdown/HTML/JSON) preserving layout. Supports 90+ languages.",
            inputs=[
                io.Image.Input("image"),
                io.Combo.Input("model", options=MODEL_NAMES, default=MODEL_NAMES[0]),
                io.String.Input("prompt", default="", multiline=True, optional=True),
                io.Combo.Input("output_format", options=OUTPUT_FORMATS, default="markdown"),
            ],
            outputs=[
                io.String.Output(display_name="text"),
            ],
            is_output_node=True,
        )

    @classmethod
    def _parse_model_option(cls, model_option: str):
        """Parse 'owner/repo/filename.gguf' into (repo_id, filename)."""
        parts = model_option.split("/")
        repo_id = f"{parts[0]}/{parts[1]}"
        filename = "/".join(parts[2:])
        return repo_id, filename

    @classmethod
    def _ensure_downloaded(cls, repo_id: str, filename: str) -> str:
        """Download GGUF file from HuggingFace if not present. Returns local path."""
        from huggingface_hub import hf_hub_download

        local_path = os.path.join(MODELS_DIR, filename)
        if not os.path.exists(local_path):
            print(f"[ChandraOCR2] Downloading {filename} from {repo_id}...")
            hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                local_dir=MODELS_DIR,
            )
            print(f"[ChandraOCR2] Download complete: {local_path}")
        return local_path

    @classmethod
    def _load_model(cls, model_option: str):
        if cls._model is not None and cls._model_name == model_option:
            return cls._model

        from transformers import AutoModelForImageTextToText, AutoProcessor

        os.makedirs(MODELS_DIR, exist_ok=True)

        repo_id, filename = cls._parse_model_option(model_option)
        local_path = cls._ensure_downloaded(repo_id, filename)

        # Load from local MODELS_DIR so transformers doesn't re-download the GGUF
        model = AutoModelForImageTextToText.from_pretrained(
            MODELS_DIR,
            gguf_file=filename,
            torch_dtype=torch.bfloat16,
            device_map="auto",
        )
        model.eval()
        # Processor comes from the original model repo (GGUF repos don't include processor files)
        model.processor = AutoProcessor.from_pretrained(
            "datalab-to/chandra-ocr-2",
            cache_dir=MODELS_DIR,
        )
        model.processor.tokenizer.padding_side = "left"

        cls._model = model
        cls._model_name = model_option
        return model

    @classmethod
    def execute(cls, image, model, output_format, prompt=None) -> io.NodeOutput:
        try:
            from chandra.model.hf import generate_hf
            from chandra.model.schema import BatchInputItem
            from chandra.output import parse_markdown
        except ImportError:
            import subprocess
            import sys

            try:
                # Install chandra-ocr without deps to avoid overwriting ComfyUI's torch/transformers
                subprocess.check_call([sys.executable, "-m", "pip", "install", "chandra-ocr[hf]", "--no-deps"])
                # Install only the deps that ComfyUI doesn't already ship
                subprocess.check_call([sys.executable, "-m", "pip", "install",
                    "beautifulsoup4>=4.14.2", "filetype", "markdownify==1.1.0", "openai",
                    "pypdfium2", "python-dotenv>=1.1.1", "six>=1.17.0", "accelerate",
                ])
            except Exception as e:
                return io.NodeOutput(f"Error installing chandra-ocr: {e}")

            try:
                from chandra.model.hf import generate_hf
                from chandra.model.schema import BatchInputItem
                from chandra.output import parse_markdown
            except ImportError as e:
                return io.NodeOutput(f"Error: failed to import chandra after install: {e}")

        # Resolve friendly model name to actual HuggingFace path
        model_path = MODEL_OPTIONS[model]

        # Convert ComfyUI image tensor [B, H, W, C] float32 [0,1] to PIL
        img_tensor = image[0]
        img_np = (img_tensor.cpu().numpy() * 255).astype(np.uint8)
        pil_image = Image.fromarray(img_np)

        loaded_model = cls._load_model(model_path)

        # Build batch input
        batch_kwargs = {"image": pil_image, "prompt_type": "ocr_layout"}
        if prompt and prompt.strip():
            batch_kwargs["prompt"] = prompt.strip()

        batch = [BatchInputItem(**batch_kwargs)]
        result = generate_hf(batch, loaded_model)[0]

        # Parse output based on format
        if output_format == "markdown":
            text = parse_markdown(result.raw)
        elif output_format == "html":
            text = result.raw
        else:
            from chandra.output import parse_chunks

            chunks = parse_chunks(result.raw)
            text = json.dumps(chunks, indent=2, ensure_ascii=False)

        return io.NodeOutput(text)

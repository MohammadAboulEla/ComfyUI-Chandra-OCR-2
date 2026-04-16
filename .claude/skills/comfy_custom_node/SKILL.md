# ComfyUI Nodes 2.0 (V3 API)

## Overview

ComfyUI supports two node registration systems:
- **V1** — `NODE_CLASS_MAPPINGS` + `INPUT_TYPES` / `FUNCTION` (old way, still works)
- **V3** — `io.ComfyNode` + `define_schema()` + `execute()` (Nodes 2.0)

**Critical rule:** ComfyUI uses `elif` when loading modules — if `NODE_CLASS_MAPPINGS` is present, `comfy_entrypoint` is **never called**. So while migrating, register V3 nodes directly in `NODE_CLASS_MAPPINGS` alongside V1 nodes.

---

## 1. Creating a V3 Node

```python
from comfy_api.latest import io

class MyNode(io.ComfyNode):

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="Pixaroma_MyNode",       # unique ID, use a prefix
            display_name="My Node",
            category="Pixaroma",
            description="What this node does",
            inputs=[
                io.Image.Input("image"),
                io.Int.Input("count", default=1, min=0, max=100),
                io.String.Input("prompt", multiline=True),
                io.Combo.Input("mode", options=["option1", "option2"]),
                io.Mask.Input("mask", optional=True),
            ],
            outputs=[
                io.Image.Output(display_name="result"),
            ],
        )

    @classmethod
    def execute(cls, image, count, prompt, mode, mask=None) -> io.NodeOutput:
        result = 1.0 - image  # example: invert image
        return io.NodeOutput(result)
```

### What changed in Nodes 2.0

Nodes 2.0 migrated the ComfyUI frontend from LiteGraph canvas rendering to **Vue 3**. This affects custom nodes in a few ways:

| | Status |
|---|---|
| `app.registerExtension()` | ✅ Still works |
| `beforeRegisterNodeDef` | ✅ Still the primary hook (not deprecated) |
| `addDOMWidget` | ✅ Still works — now renders inside `DomWidgets.vue` |
| `getCustomWidgets` | ✅ Still works |
| Monkey-patching `app` / LiteGraph prototypes | ❌ Deprecated |
| `/scripts/ui.js` and legacy imports | ❌ Being removed — audit and replace |

**V3 Python `define_schema` handles standard inputs (Int, Float, String, Combo…) with zero JS.** Custom DOM widgets still need JS — no declarative Vue widget API exists yet for third-party nodes.

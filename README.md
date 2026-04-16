---
license: other
tags:
  - ocr
  - pdf
  - markdown
  - layout
  - text-generation-inference
language:
  - en
base_model:
  - datalab-to/chandra-ocr-2
pipeline_tag: image-text-to-text
library_name: transformers
---

# **chandra-ocr-2-GGUF**

> [Chandra-OCR-2](https://huggingface.co/datalab-to/chandra-ocr-2) from [Datalab](https://huggingface.co/datalab-to) is a state-of-the-art OCR model that outputs structured markdown, HTML, or JSON while preserving precise layout information from images and PDFs across 90+ languages.

## Model Files

| File Name                      | Quant Type  | File Size | File Link                                                                                               |
| ------------------------------ | ----------- | --------- | ------------------------------------------------------------------------------------------------------- |
| chandra-ocr-2.BF16.gguf        | BF16        | 9.7 GB    | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.BF16.gguf)        |
| chandra-ocr-2.F16.gguf         | F16         | 9.7 GB    | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.F16.gguf)         |
| chandra-ocr-2.F32.gguf         | F32         | 19.4 GB   | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.F32.gguf)         |
| chandra-ocr-2.Q8_0.gguf (default) | Q8_0        | 5.16 GB   | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.Q8_0.gguf)        |
| chandra-ocr-2.mmproj-bf16.gguf | mmproj-bf16 | 676 MB    | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.mmproj-bf16.gguf) |
| chandra-ocr-2.mmproj-f16.gguf  | mmproj-f16  | 676 MB    | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.mmproj-f16.gguf)  |
| chandra-ocr-2.mmproj-f32.gguf  | mmproj-f32  | 1.33 GB   | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.mmproj-f32.gguf)  |
| chandra-ocr-2.mmproj-q8_0.gguf | mmproj-q8_0 | 367 MB    | [Download](https://huggingface.co/Makadi86/chandra-ocr-2-GGUF/blob/main/chandra-ocr-2.mmproj-q8_0.gguf) |

## Benchmarks

olmOCR Benchmark

![image.png](https://huggingface.co/datalab-to/chandra-ocr-2/resolve/main/bench.png)

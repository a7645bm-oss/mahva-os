# MAHVA OS local model: Qwen3.5-0.8B Q4_0

- Repository: ggml-org/Qwen3.5-0.8B-GGUF
- File: Qwen3.5-0.8B-Q4_0.gguf
- Format: GGUF, 4-bit Q4_0
- File size: 563,036,064 bytes (about 537 MiB)
- License: Apache-2.0
- Runtime: llama.cpp, generic x86-64 CPU build (AVX/AVX2 not required)
- Context configured: 1,536 tokens
- Parallel requests: 1
- Generation threads: 2
- Model endpoint: 127.0.0.1:8088 (loopback only, API key protected)

Qwen3.5-0.8B is the local assistant model in this release. It is small enough
for experimentation on modest hardware, but Persian quality and response speed
remain limited compared with larger models. The runtime is CPU-only, uses two
generation threads, and is disabled by default; actual speed varies significantly
with processor generation, memory pressure and response length.

The model is stored at:
 /usr/share/nova/models/Qwen3.5-0.8B-Q4_0.gguf

No model request is sent to a cloud API. Chat history remains in application
memory and is not written to disk.

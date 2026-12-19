# Nova local model: Qwen3.5-0.8B Q4_0

- Repository: ggml-org/Qwen3.5-0.8B-GGUF
- File: Qwen3.5-0.8B-Q4_0.gguf
- Format: GGUF, 4-bit Q4_0
- File size: 563,036,064 bytes (about 537 MiB)
- License: Apache-2.0
- Runtime: llama.cpp, generic x86-64 CPU build (AVX/AVX2 not required)
- Context configured for preview 0.2: 2,048 tokens
- Parallel requests: 1
- Generation threads: 2
- Model endpoint: 127.0.0.1:8088 (loopback only, API key protected)

Qwen3.5-0.8B is the first local assistant model in this prototype. It is
small enough for experimentation on modest hardware, but its Persian quality
and response speed remain limited compared with larger models. A direct test
on the four-vCPU build host produced coherent short Persian prose at about
6.5 generated tokens/second; performance on end-user hardware will vary.

The model is stored at:
 /usr/share/nova/models/Qwen3.5-0.8B-Q4_0.gguf

No model request is sent to a cloud API. Chat history remains in application
memory and is not written to disk.

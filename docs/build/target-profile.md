# Hardware target profile

Primary compatibility target: x86_64 systems with 4 GB RAM and a modest CPU.

Initial design targets (not yet measured):
- XFCE idle memory: aim below 900 MiB, depending on drivers/services
- Model: unloaded until requested
- Model context: start at 1024-2048 tokens
- Single inference at a time
- AI runtime: CPU-compatible build
- ISO: aim below 2.5 GiB, then measure and optimize

The model's disk size and runtime RAM are separate quantities. A small GGUF
file can still require substantially more memory while generating tokens.

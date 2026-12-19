# Nova Linux 0.1 architecture

## Layers
1. Debian base and systemd
2. XFCE desktop, LightDM, NetworkManager and PipeWire
3. Nova UI (GTK4)
4. Nova Agent (intent parsing, context and planner)
5. Policy engine and typed Tool Registry
6. Privileged broker using D-Bus and Polkit
7. Optional local model runtime (llama.cpp-compatible adapter)

## Resource policy
- Do not load the language model at login.
- Start the model on demand and unload it after an idle timeout.
- Keep one inference request active on low-memory systems.
- Cap context and generation length on low-memory profiles.
- Prefer deterministic system APIs for simple operations.
- Never let model output become a shell command.

## Prototype 0.1
This build focuses on proving the base image and UI. The visible assistant is
explicitly marked as demo mode and supports read-only system summaries.
The final model and privileged management services are out of scope.

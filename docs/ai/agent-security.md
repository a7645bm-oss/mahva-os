# Nova Agent security boundary

The prototype never executes a model-generated shell string.

The model may request only these typed, allowlisted read-only operations:
- get_system_info
- get_memory_status
- get_disk_status
- list_home (restricted to the live user's home directory)

The inference server and agent API bind to loopback addresses only. The
inference server requires a local API key. The agent runs as the unprivileged
live user and has no sudo or Polkit elevation. There is no generic command
execution endpoint. Chat history remains in application memory and is not
written to disk.

Package installation, service management, file deletion, permissions changes,
partition changes and other state-changing operations are intentionally
unavailable in this preview.

# Nova Linux 0.2 build

Nova 0.2 is a live preview only. The Debian installer remains disabled.

The build is split into two isolated containers:
- live-build creates the Debian live image;
- a separate build compiles a generic x86-64 llama.cpp server.

The model is packaged as a local GGUF file. Model inference and the Nova
agent run as unprivileged services and bind only to loopback. The model API
is protected by a local API key. Model output can call only the typed,
read-only agent tools; arbitrary shell execution is not implemented.

Build from the project root using the script scripts/build-iso-docker.sh.

After building, verify the ISO hash and inspect BIOS/UEFI boot entries.
The final desktop still needs graphical testing in a VM or on physical hardware.

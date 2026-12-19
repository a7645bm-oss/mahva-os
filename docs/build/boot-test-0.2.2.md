# Nova Linux 0.2.2 — Boot and runtime test

**Test date:** 2026-12-19  
**Environment:** Instabox / QEMU, BIOS boot, TCG software emulation  
**ISO:** `nova-linux-0.2.2-amd64-amd64.hybrid.iso`  
**Size:** 1,660,944,384 bytes  
**SHA-256:** `9a2e17537e292911bc80610ebdef4580435b89ee49fc323dbc59c1dc251b6567`

## Findings and correction

The 0.2.1 image disabled APT recommendations (`--apt-recommends false`) but did not explicitly install Debian's `user-setup` package. In Trixie Live, `live-config` uses that package to create the configured live user and apply its password and group settings. As a result, the previous image did not reliably provision the intended `nova` account.

Version 0.2.2 explicitly includes `user-setup` in `nova-base.list.chroot`. The Live hook also fails the image build if the package is missing. The unrelated UKUI PolicyKit authentication agent was removed and `mate-polkit` was installed for XFCE.

## Verified in the running guest

- ISO boots through the BIOS path and reaches the XFCE live desktop.
- No unexpected password prompt appeared during this boot.
- The active desktop user is `nova`, UID/GID 1000.
- The account belongs to `sudo`, `audio`, `cdrom`, `dip`, `video`, `plugdev`, `users`, and `netdev` (plus its primary group).
- `systemctl is-active live-config.service` returned `active`.
- `nova-llm.service` and `nova-agent.service` both returned `active`.
- LLM health endpoint `127.0.0.1:8088/health` returned `{"status":"ok"}`.
- Agent health endpoint `127.0.0.1:8765/health` returned `{"ok": true, "model_ready": true, "model": "nova-qwen3.5-0.8b"}`.

## Remaining limitation

A real `POST /chat` test was attempted with a RAM-status request. It did not complete before the 150-second client timeout. The llama-server journal recorded prompt processing of 138 tokens at about 1.25 tokens/second under QEMU TCG; processing was still at 97% at roughly 111 seconds. This is an emulation-performance limitation observed during this test, not a Live boot failure. Full chat response and the chat window's end-to-end UI flow remain unverified.

## Evidence files

- `tests/nova-0.2.2-desktop-final.png` — clean XFCE desktop, with no login/password dialog.
- `tests/nova-0.2.2-agent-health-large.png` — live user, group and agent-health checks.
- `tests/nova-0.2.2-llm-journal.png` — llama-server ready and prompt-processing trace.
- `tests/nova-0.2.2-desktop-clean1.png` — service/API test output including chat timeout.

## Result

**Live boot and account provisioning: PASS.**  
**Nova model/agent startup and health checks: PASS.**  
**Full chat generation in QEMU TCG: NOT VERIFIED (150-second timeout).**

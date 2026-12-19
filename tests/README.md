# Nova Linux 0.2 test checklist

- [ ] Build completes with Debian live-build.
- [ ] ISO checksum can be verified.
- [ ] BIOS and UEFI boot catalogue entries are present.
- [ ] Boot succeeds in a UEFI virtual machine.
- [ ] Boot succeeds in a legacy BIOS virtual machine where supported.
- [ ] XFCE session starts without manual configuration.
- [ ] Single bottom taskbar is shown.
- [ ] Pastel wallpaper, light Arc theme and Papirus icons are selected.
- [ ] Persian keyboard, font shaping and right-to-left input work.
- [ ] Nova icon appears at top of desktop after login.
- [ ] Notification animates from a round icon to a message-sized bubble.
- [ ] Clicking the icon or bubble opens the assistant window.
- [ ] llama-server and nova-agent start as unprivileged services.
- [ ] Model API listens on loopback and requires its local API key.
- [ ] Persian chat and read-only RAM/disk/system tools work.
- [ ] No model-generated shell string is executed.
- [ ] Desktop remains usable when the assistant is closed.
- [ ] Measure idle RAM, inference latency, CPU usage, ISO size and first-login time.

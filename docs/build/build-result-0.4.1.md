# Nova Linux 0.4.1

Compatibility rebuild after the 0.4.0 graphical-session test.

- Restores Debian XFCE and Xorg meta packages so all expected session services, input modules and display drivers are included.
- Retains the standard XFCE tasklist panel layout at the bottom of the display.
- Keeps the Computer shortcut, categorized Settings UI, softer task-button/context-menu CSS and reduced-cost notice animation.
- Keeps the existing Papirus icon theme and locally bundled Qwen3.5 model.
- Narrows firmware packages and retains apt cache/locale cleanup for image-size reduction.
- Adds VGA and serial kernel consoles for boot diagnostics.

The ISO is still a Live preview and does not install to disk.

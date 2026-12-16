# Pulse desktop identity

Pulse Weather OS uses LXQt as its desktop environment, configured as a restrained, practical meteorology workstation. The Pulse-specific presentation lives in this repository's overlays rather than a fork of every upstream desktop component.

## Included branding

- Original Pulse Weather OS SVG wallpaper at `/usr/share/backgrounds/pulse/pulse-default.svg`.
- PCManFM-Qt system defaults under `/etc/xdg/pcmanfm-qt/lxqt/settings.conf`, selecting the Pulse wallpaper with stretch mode.
- LXQt session defaults under `/etc/xdg/lxqt/lxqt.conf`.
- Pulse QSS theme overlays under `/usr/share/lxqt/themes/pulse/`.
- A Pulse Weather Center launcher and local welcome page.
- The welcome page clearly labels this as a development build and explains the live/archived/model/experimental data distinction.

## Important boundaries

LXQt, Qt, Debian, SDDM, and other included software remain upstream projects and retain their own names, copyrights, and licenses. Pulse owns its original branding, configuration, artwork, and applications; it does not claim ownership of upstream code or remove required license notices. This keeps the OS recognizable as Pulse without creating an unsafe or legally misleading wholesale rebrand of third-party software.

The wallpaper and session defaults are configured in the image, but their appearance and precedence against user-created configuration still require verification in a booted ISO. The build still needs an actual ISO build and live-session test.

# ThinkPad T480 Hackintosh — macOS Tahoe

OpenCore configurations and field notes for running **macOS Tahoe 26.7.2** on a **Lenovo ThinkPad T480**. Start with the USB recovery guide if Tahoe is already on your internal SSD and the laptop stopped booting.

| Profile | Use it for | OpenCore |
|---|---|---|
| [USB recovery](docs/usb-recovery.md) | Rebuild a removable OpenCore boot drive from the upstream T480 release. | Bundled with T480 EFI v2.5 |
| [Tahoe 26.7.2 reference](docs/tahoe-setup.md) | Recreate the configuration used on the project laptop and review the hardware-specific parts. | 1.0.8 |

The repository includes editable configuration templates. The guides link to the required upstream downloads and explain how to supply your own SMBIOS identity.

## Reference hardware and results

The project laptop has a Core i5-8350U, Intel UHD 620 graphics, a 1920 × 1080 internal panel, and 32 MiB of preallocated graphics memory. It ran Tahoe 26.7.2 (build 25G332, Darwin 25.6.0) with the MacBookPro16,2 SMBIOS. Other T480 CPU, display and wireless configurations need their own checks.

| Feature | Observation on the project laptop |
|---|---|
| Internal SSD boot | Confirmed with the machine's personalized EFI. |
| Built-in speakers and 3.5 mm jack | Sound and automatic headphone switching confirmed by the owner. |
| Behringer USB audio | Functioning per the owner. Models and channel counts were unrecorded. |
| Internal microphone | Detected by macOS. Recording remains unverified. |
| Wi-Fi | Intel Wi-Fi worked through itlwm and HeliPort. |
| Bluetooth | Left disabled after freezes and kernel panics during testing. The cause remains unknown. |
| External picture | A Hisense display via an Acer USB-C-to-HDMI adapter was stable at 2560 × 1440 at 60 Hz. 3840 × 2160 at 30 Hz was also observed. |
| HDMI audio and 4K at 60 Hz | HDMI audio remains unverified. The experimental 4K60 mode produced a picture briefly, then lost the signal. |
| Dual batteries | macOS reported combined capacity. Charging of each battery remains unverified. |

Both published configurations passed OpenCore schema and file-reference checks using local copies of the dependencies. Physical confirmation applies to the personalized installation above. Booting the public templates on the laptop, or on other T480 variants, remains to be verified.

## How we got here

1. The first T480 recovery media used a Valnoxy-derived EFI with OpenCore 1.0.0, MacBookPro15,2 and a Sonoma recovery image. A QEMU test reached the macOS kernel handoff.
2. When a reused USB carried OpenCore settings for an HP Victus, we rebuilt its boot directory from the T480-specific tetenc555 v2.5 release. We enabled the built-in picker and disabled the CPUFriend profile tuned for the upstream author's i7. The [USB recovery guide](docs/usb-recovery.md) reproduces that route.
3. The later internal installation used OpenCore 1.0.8 and MacBookPro16,2. Tahoe-specific audio and battery changes followed. The [technical notes](docs/tahoe-setup.md) cover the changes that mattered and describe the remaining limitations.

For an issue, include your T480 CPU, display, Wi-Fi card, adapter if relevant, BIOS version, macOS build, OpenCore version, and the final visible boot message or a cropped photo. Redact your SMBIOS identity, MAC addresses, saved network names and credentials.

See [component sources and attribution](docs/sources.md).

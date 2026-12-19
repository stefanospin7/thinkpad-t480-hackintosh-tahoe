# Tahoe 26.7.2 reference profile

Use [the configuration template](../configs/tahoe-26.7.2.plist) with **OpenCore 1.0.8**. The project laptop reported build 25G332 and Darwin 25.6.0. The profile keeps the active Tahoe audio, battery and USB settings. The public template disables the experimental T480FB and T480HDMI kexts and removes the DVMT probe from the picker by disabling its entry.

## Reconstruct locally

1. Back up your working EFI. Start with OpenCore 1.0.8 x64 or a matching, known-good T480 EFI. Place `BOOTx64.efi` in `EFI/BOOT`, and `OpenCore.efi` and the template (renamed `config.plist`) in `EFI/OC`. Obtain OpenRuntime and AudioDxe from OpenCore. Use the ACPI and HFS driver notes to review the remaining EFI dependencies. [Component sources](sources.md)
2. Populate `EFI/OC/Kexts` using the [version inventory](kext-inventory.tsv). Copy whole kext bundles, including enabled nested plug-ins. Use the same Lilu-before-SimpleHDA order as the template. Generate and verify a USB map for your hardware at `Kexts/USBMap.kext`, or update the config entry to match the bundle name you generated. The ACPI table names in `ACPI → Add` must match the files you actually install.
3. With the new EFI still using blank identity fields, run the validator. It checks enabled references plus common identity and Wi-Fi credential fields. The [reference hash list](reference-efi.sha256) identifies files from the original build and can help compare candidate files. A different hash calls for a provenance and compatibility check.

   ```sh
   python3 tools/efi.py efi /path/to/EFI --ocvalidate /path/to/ocvalidate
   ```

4. Add your own MacBookPro16,2 SMBIOS values as described in the [recovery guide](usb-recovery.md#assemble-the-recovery-efi). Review relevant settings for your machine, including the USB map, display properties, Wi-Fi hardware and OpenCore's `SecureBootModel` (the reference value is `Disabled`). Run `ocvalidate` after you personalize the config. Test from USB with the lid open before moving a working setup to the internal EFI partition.

## Audio

The ALC257 uses layout 86 (`layout-id` data `56 00 00 00`) at `PciRoot(0x0)/Pci(0x1F,0x3)`. The Tahoe setup uses Lilu 1.7.2, SimpleHDA 1.0.3 RELEASE on Darwin 25, and `DisableLinkeditJettison`. AppleALC is capped at Darwin 24.99.99. The confirmed test used the built-in speakers and headphone jack with no extra HAL package. Use `system_profiler SPAudioDataType` to inspect devices, then test actual playback and headphone switching. Digital audio over HDMI remains an open item. [AppleALC changelog](https://github.com/acidanthera/AppleALC/blob/master/Changelog.md) · [SimpleHDA v1.0.3](https://github.com/laobamac/SimpleHDA/releases/tag/v1.0.3)

## Batteries, USB and wireless

- `SSDT-BATX-Tahoe.aml`, ECEnabler 1.0.5 and SMCBatteryManager expose both batteries as one logical battery. Load one BATX variant. The reference profile leaves the old `_OSI → XOSI` rename disabled after a missing-method error. Compare reported capacity and charging behavior over time before drawing conclusions about either battery.
- The observed USB map kept XHC HS01–06, HS09–10 and SS01–04, plus XHC2 HS01 and SS01. Check every exposed port with both USB 2 and USB 3 devices. [CorpNewt USBMap](https://github.com/corpnewt/USBMap)
- Intel Wi-Fi uses itlwm with HeliPort. Set up networks in the app. Four Bluetooth-related kexts stay disabled after hangs and kernel panics during experiments. Keep Wi-Fi and Bluetooth validation separate. [itlwm](https://github.com/OpenIntelWireless/itlwm/releases/tag/v2.3.0) · [HeliPort](https://github.com/OpenIntelWireless/HeliPort/releases)

## External display and lid

The stable result was QHD at 60 Hz through an Acer USB-C-to-HDMI adapter with a Hisense display. 4K30 produced a picture. 4K60 showed a brief picture, then black screens, even when macOS reported 60 Hz. The local framebuffer experiment targeted Darwin 25.6.0 and did not change firmware DVMT allocation. The public profile keeps that experiment disabled. HDMI audio remains to be verified.

Closing and reopening the lid worked in QHD with external power and peripherals connected. The test machine also had system sleep disabled via a macOS setting. Treat the observed result as specific to that setup and validate normal sleep and battery behavior on your machine.

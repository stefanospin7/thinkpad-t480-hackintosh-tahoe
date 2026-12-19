# Boot an existing Tahoe installation from USB

Use a spare USB drive with a FAT32 volume or the EFI System Partition on your existing installer USB. Back up the current EFI on any drive you plan to reuse. This procedure only needs OpenCore on USB when macOS is already installed on the internal SSD.

## Assemble the recovery EFI

1. Download [T480_2.5.zip from the tetenc555 T480 release](https://github.com/tetenc555/Opencore-ThinkPad-T480/releases/tag/v2.5). The builder checks the release archive's SHA-256 before copying files. [Download the OpenCore 1.0.5 RELEASE archive](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.5) and extract its matching `ocvalidate` utility.
2. In the repository root, run the builder with Python 3. Point `--output` to a new directory on your computer.

   ```sh
   python3 tools/efi.py recovery /path/to/T480_2.5.zip \
     --output ./EFI --ocvalidate /path/to/ocvalidate
   ```

3. Open `EFI/OC/config.plist`. For an existing installation, use the identity from your own known-good T480 configuration where the SMBIOS model matches. For a fresh identity, generate values for the profile's model and fill `SystemSerialNumber`, `MLB`, `SystemUUID`, and the six-byte `ROM` in `PlatformInfo → Generic`. Keep those values local. Run `ocvalidate` again after editing. [Dortania PlatformInfo guidance](https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/kaby-lake.html#platforminfo)
4. Copy the completed `EFI` directory to the root of the USB's FAT32 boot volume. Check that the drive contains `EFI/BOOT/BOOTx64.efi` and `EFI/OC/config.plist`. Eject it after copying.

The recovery profile uses **MacBookPro15,2** and a text picker. It inherits the upstream Tahoe hardware configuration and is intended for selecting the internal volume and troubleshooting startup. The later internal installation profile uses its own MacBookPro16,2 configuration.

## Start the T480

1. Connect the USB drive and press **F12** at the Lenovo logo. Select the USB's UEFI entry. [Lenovo's ThinkPad USB boot guide](https://support.lenovo.com/us/en/solutions/ht118361-how-to-boot-from-a-usb-drive-thinkpad)
2. In OpenCore, select the internal macOS volume by its name. The installer entry, if your USB contains one, starts the macOS installer.
3. Verify that macOS reaches the desktop. Keep the USB available while testing changes to the internal EFI.

If F12 lists the USB but OpenCore fails to appear, check the FAT32 volume and the `EFI/BOOT/BOOTx64.efi` path. If OpenCore appears but the internal volume is missing, check whether the SSD appears in firmware and verify that the EFI matches the profile you assembled. Record the last visible message if macOS starts loading and stalls. [Dortania OpenCore boot troubleshooting](https://dortania.github.io/OpenCore-Install-Guide/troubleshooting/extended/opencore-issues.html)

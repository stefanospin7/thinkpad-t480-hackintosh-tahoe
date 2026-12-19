#!/usr/bin/env python3
"""Build a blank-identity recovery EFI or validate a local OpenCore EFI."""

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import plistlib
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
RECOVERY_SHA256 = "73372186f155b079f2dba438e195df7d603389e66789fe11e87aeda94de6e709"
REFERENCES = (
    ("ACPI", "Add", "ACPI", "Path"),
    ("UEFI", "Drivers", "Drivers", "Path"),
    ("Kernel", "Add", "Kexts", "BundlePath"),
    ("Misc", "Tools", "Tools", "Path"),
)


def read_plist(path):
    with path.open("rb") as source:
        return plistlib.load(source)


def check_privacy(path):
    config = read_plist(path)
    generic = config["PlatformInfo"]["Generic"]
    if any(generic[key] for key in ("MLB", "SystemSerialNumber", "SystemUUID")):
        raise ValueError(f"{path}: remove the SMBIOS identity")
    if generic["ROM"] != bytes(6):
        raise ValueError(f"{path}: replace ROM with six zero bytes")
    security = config["Misc"]["Security"]
    if any(security[key] for key in ("EnablePassword", "PasswordHash", "PasswordSalt")):
        raise ValueError(f"{path}: remove OpenCore password settings")
    return config


def inspect_config(path, validator):
    config = check_privacy(path)
    subprocess.run([str(validator.resolve()), str(path)], check=True)
    return config


def verify_efi(efi, validator):
    oc = efi / "OC"
    config = inspect_config(oc / "config.plist", validator)
    required = [efi / "BOOT/BOOTx64.efi", oc / "OpenCore.efi"]
    for section, key, folder, field in REFERENCES:
        for entry in config[section][key]:
            if not entry["Enabled"]:
                continue
            path = oc / folder / entry[field]
            if section == "Kernel":
                required.extend(path / entry[k] for k in ("ExecutablePath", "PlistPath") if entry[k])
            else:
                required.append(path)
    for path in required:
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing or empty file: {path}")

    wifi = oc / "Kexts/itlwm.kext/Contents/Info.plist"
    if wifi.is_file():
        for personality in read_plist(wifi).get("IOKitPersonalities", {}).values():
            for network in personality.get("WiFiConfig", {}).values():
                if network.get("ssid") or network.get("password"):
                    raise ValueError(f"{wifi}: remove saved Wi-Fi networks")
    print(f"Verified enabled OpenCore references and checked identity fields in {efi}")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_recovery(archive, output, validator):
    if output.exists():
        raise ValueError(f"Choose a new output directory: {output}")
    if sha256(archive) != RECOVERY_SHA256:
        raise ValueError("The archive does not match the SHA-256 for T480_2.5.zip")
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        efi = Path(temporary) / "EFI"
        with zipfile.ZipFile(archive) as release:
            for member in release.infolist():
                parts = PurePosixPath(member.filename).parts
                if member.is_dir() or len(parts) < 3 or parts[0] != "efi":
                    continue
                if parts[-1] == ".DS_Store":
                    continue
                folder = {"Boot": "BOOT", "oc": "OC"}[parts[1]]
                path = efi.joinpath(folder, *parts[2:])
                path.parent.mkdir(parents=True, exist_ok=True)
                with release.open(member) as source, path.open("wb") as target:
                    shutil.copyfileobj(source, target)
        shutil.copyfile(ROOT / "configs/usb-recovery-v2.5.plist", efi / "OC/config.plist")
        verify_efi(efi, validator)
        efi.rename(output)
    print(f"Created {output}. Set your own SMBIOS values before booting.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name in ("config", "efi", "recovery"):
        command = modes.add_parser(name)
        command.add_argument("path", type=Path)
        command.add_argument("--ocvalidate", type=Path, required=True)
        if name == "recovery":
            command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.mode == "config":
            inspect_config(args.path, args.ocvalidate)
        elif args.mode == "efi":
            verify_efi(args.path, args.ocvalidate)
        else:
            build_recovery(args.path, args.output, args.ocvalidate)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()

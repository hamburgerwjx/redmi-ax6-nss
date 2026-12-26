"""Collect only the checked AX6 upgrade, public build metadata and signed APKs."""
import hashlib
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

from check import required, excluded, validate
from wifi import check_image

root = Path(__file__).resolve().parents[1]
tree = root / "work/tree"
logs = root / "work/logs"
target = tree / "bin/targets/qualcommax/ipq807x"
output = root / "dist"


def single(files):
    matches = list(files)
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one match, got {matches}")
    return matches[0]


def check_manifest(text):
    packages = dict(s.split(" - ", 1) for s in text.splitlines() if " - " in s)
    absent = set(required + ["kernel"]) - packages.keys()
    unwanted = packages.keys() & set(excluded)
    if absent or unwanted:
        raise SystemExit(f"Bad manifest. Missing {sorted(absent)}, unwanted {sorted(unwanted)}")
    return packages


def main():
    profile = (logs / "profile.txt").read_text().strip()
    validate((tree / ".config").read_text(), profile)
    image = single(target.glob("*-redmi_ax6-stock-squashfs-sysupgrade.bin"))
    if not 1024**2 < image.stat().st_size < 90 * 1024**2:
        raise SystemExit("Image outside the recipe's size limits. Verify the NAND layout.")
    with tarfile.open(image) as archive:
        for part in ("kernel", "root"):
            entry = single(m for m in archive if m.name.endswith("/" + part))
            if not entry.isfile() or not entry.size:
                raise SystemExit(f"Empty {part}")
            if part == "root":
                with archive.extractfile(entry) as rootfs:
                    check_image(rootfs, tree)
    meta = logs / "metadata.json"
    subprocess.run([tree / "staging_dir/host/bin/fwtool", "-i", meta, image], check=True)
    info = json.loads(meta.read_text())
    if "redmi,ax6-stock" not in info.get("new_supported_devices", info.get("supported_devices", [])):
        raise SystemExit("Wrong board in sysupgrade metadata")
    manifest = single(target.glob("*.manifest"))
    packages = check_manifest(manifest.read_text())
    files = sorted(p for p in (tree / "bin").rglob("*.apk")
                   if p.is_file() and not p.is_symlink())
    modules = [p for p in files if p.name.startswith("kmod-")]
    if profile == "all" and not any(p.name.startswith("kmod-veth-") for p in modules):
        raise SystemExit("No matching optional kmod-veth package")
    output.mkdir()
    for file in [image, manifest, meta, root / "sources.lock", root / "ax6.config",
                 logs / "diffconfig.txt", logs / "expanded.config", logs / "profile.txt"]:
        shutil.copyfile(file, output / file.name)
    shutil.copyfile(root / f"{profile}.config", output / f"{profile}.config")
    for file in target.glob("*.buildinfo"):
        shutil.copyfile(file, output / file.name)
    with tarfile.open(output / "packages.tar.gz", "w:gz", compresslevel=1) as archive:
        for file in files:
            archive.add(file, arcname=str(file.relative_to(tree / "bin")), recursive=False)
    (output / "packages.txt").write_text("".join(str(p.relative_to(tree / "bin"))+"\n" for p in files))
    report = (f"Kernel {packages['kernel']}\nImage size {image.stat().st_size:,} bytes\n"
              f"{len(packages)} installed packages, {len(files)} archived packages "
              f"including {len(modules)} kmod files\n")
    (output / "build.txt").write_text(report)
    print(report)
    sums = []
    for file in sorted(output.iterdir()):
        if not file.is_file() or file.is_symlink():
            raise SystemExit("Invalid output")
        with file.open("rb") as stream:
            sums.append(f"{hashlib.file_digest(stream, 'sha256').hexdigest()}  {file.name}\n")
    (output / "SHA256SUMS").write_text("".join(sums))


if __name__ == "__main__":
    main()

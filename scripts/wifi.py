"""Keep new AX6 access points disabled and check the packaged generator."""
from pathlib import Path
import re
import subprocess
import tempfile

GENERATOR = "lib/wifi/mac80211.uc"
SOURCE = Path("package/network/config/wifi-scripts/files") / GENERATOR
DISABLED = "set ${si}.disabled='1'"


def check_defaults(text):
    if (text.count("set ${si}.disabled=") != 1 or DISABLED not in text.splitlines()
            or "set ${si}.key=" in text):
        raise SystemExit("Expected disabled new Wi-Fi interfaces with no generated key")


def configure(text):
    # Only touch the new wifi-iface template, after upstream skips known radios.
    guard = "if (radio_exists(phy.path, macaddr, phy_name, radio.index))"
    if guard not in text or not text.split(guard, 1)[1].lstrip().startswith("continue;"):
        raise SystemExit("Review upstream handling of existing wireless settings")
    before, marker, template = text.partition("set ${si}=wifi-iface\n")
    if not marker or guard not in before:
        raise SystemExit("Review upstream Wi-Fi interface template")
    original = r"^set \$\{si\}\.key=[^\n]*\nset \$\{si\}\.disabled='0'$"
    template, count = re.subn(original, DISABLED, template, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit("Review upstream Wi-Fi key and enable defaults")
    result = before + marker + template
    check_defaults(result)
    return result


def check_image(rootfs, tree):
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / "root.squashfs"
        image.write_bytes(rootfs.read())
        actual = subprocess.check_output(["unsquashfs", "-cat", image, GENERATOR])
    check_defaults(actual.decode())
    if actual != (tree / SOURCE).read_bytes():
        raise SystemExit("Packaged Wi-Fi generator differs from the prepared source")
    print("Verified new Wi-Fi interfaces disabled with no generated key in SquashFS")


if __name__ == "__main__":
    SOURCE.write_text(configure(SOURCE.read_text()))
    print("Prepared wired first setup for new wireless configurations")

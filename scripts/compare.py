"""Compare image package selections after defconfig, before ABI suffixes."""
from pathlib import Path

logs = Path("../logs")
# CONFIG_PACKAGE_* also includes feature switches such as dnsmasq_full_dnssec.
known = {line.split()[1] for line in Path("tmp/.packageinfo").read_text(errors="replace").splitlines()
         if line.startswith("Package: ") and line.strip() != "Package:"}


def packages(filename):
    lines = (logs / filename).read_text().splitlines()
    chosen = {line[len("CONFIG_PACKAGE_"):-2] for line in lines
              if line.startswith("CONFIG_PACKAGE_") and line.endswith("=y")}
    result = chosen & known
    if "kmod-qca-nss-drv" not in result:
        raise SystemExit(f"Check board and package metadata for {filename}")
    return result


board = packages("board-default.config")
profile = packages("expanded.config")
for label, names in (("default", board), ("profile", profile),
                     ("added", profile - board), ("removed", board - profile)):
    (logs / f"packages-{label}.txt").write_text("".join(name + "\n" for name in sorted(names)))
    print(label, len(names), "packages including", sum(p.startswith("kmod-") for p in names), "kmods")

if (logs / "profile.txt").read_text().strip() == "all":
    selected = packages("selected.config")
    if selected != profile:
        raise SystemExit(f"Image packages differ. Only selected: {sorted(selected - profile)}. "
                         f"Only all: {sorted(profile - selected)}")
    print(f"Both profiles select the same {len(profile)} image packages.")

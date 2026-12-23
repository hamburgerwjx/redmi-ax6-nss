# Redmi AX6 NSS

[繁體中文](README.zh-Hant.md) · [Build history](../../actions/workflows/build.yml) · [Prereleases](../../releases)

An experimental ImmortalWrt build recipe for **Redmi AX6** with Qualcomm NSS, Nikki, Mihomo and Tailscale. A small configuration and a list of pinned commits are enough to rebuild it. No private package server is required.

**Hardware status: untested.** The only profile is `qualcommax/ipq807x` → `redmi_ax6-stock` (board ID `redmi,ax6-stock`). The intended installation uses a single expanded 102.25 MiB rootfs and a compatible bootloader. The word “stock” in the profile name does not establish compatibility. Never use this recipe for AX6S, AX6000, another layout or first installation from OEM firmware.

## Build on GitHub

1. Fork this repository, enable Actions and open **Build Redmi AX6 NSS**.
2. Select **Run workflow** on main. Select **configure only** to preview the expanded config without compiling.
3. Choose **all** to request all selectable kernel packages, or **selected** to limit extras to the configured modules. Unavailable modules and dependency conflicts can still limit coverage. A failed build never silently changes profiles.
4. Download the matching image and package archive from the successful run. The release switch optionally publishes a numbered prerelease from main. Leave it off for private testing in your own private copy. Workflow logs and artifacts in a public repository are public.

## Build on Linux

Use a fresh checkout on an x86_64 Ubuntu 24.04 host with a case-sensitive filesystem. Budget at least 50 GiB of free space for an initial full build. Run the compiler as an unprivileged user.

```sh
scripts/dependencies.sh
scripts/prepare.sh all
scripts/build.sh
(cd dist && sha256sum --check SHA256SUMS)
```

The dependency installer uses sudo. Only the disposable GitHub runner frees space by removing preinstalled toolchains. For a new build, move the previous work and dist directories aside. The source archive cache is separate from the build output. Pinned sources help repeat a build, but generated signing keys and timestamps can change its bytes.

## What is included

- Qualcomm NSS firmware, datapath, ECM, ath11k NSS support, firewall4, dnsmasq-full and zram.
- Nikki with the stable Mihomo core, TPROXY and TUN dependencies. Supply your own profiles and access controls locally. Nikki is initially disabled.
- Tailscale with a LuCI page, WireGuard tools and LuCI support. No account, exit node, subnet routes or public proxy are provisioned.
- LuCI, ubus and rpcd modules for monitoring. Install your own least-privilege ACL and user locally. The backup list includes the Home Assistant ACL path and Tailscale state. Protect backups as secrets.

Edit [ax6.config](ax6.config) to change packages. At the package level, `y` puts a package into the image and `m` requests a separate package. Update [sources.lock](sources.lock) deliberately. Review the pinned board DTS, upgrade script, kernel version and package dependencies when changing sources. The validation list in [check.py](scripts/check.py) defines required features.

## Packages and upgrades

- Verify **SHA256SUMS** before using the files. Keep the image together with its manifest, source lock, build metadata, expanded config and **packages.tar.gz**. Check **packages.txt** for the exact package inventory.
- This recipe uses APK. Keep signature verification enabled. The official rolling userspace feeds may move ahead of this build. Review dependencies before installation. The first-boot script removes target-specific and unofficial Nikki indexes from the generated feed list.
- For extra kernel modules, extract the archive on your computer, copy the matching signed APKs and dependencies to temporary storage on the router and install them together with `apk add /tmp/<package>.apk` using actual filenames. Never mix builds, reuse old IPKs or bypass dependency checks.
- A verified build checks the profile, image metadata, archive structure, manifest and an optional module. The 90 MiB limit is a conservative filter. It cannot validate NAND geometry, free UBI blocks, bootloader compatibility, wireless performance or working NSS acceleration.
- Before flashing, inspect `ubus call system board`, `cat /proc/mtd`, the boot environment and `sysupgrade -l`. Save an encrypted backup, previous image and tested wired recovery procedure. Use `sysupgrade -T /tmp/<image>.bin` with the actual image name. Stop on any mismatch. Do not force an upgrade or assume dual-slot rollback.
- For the first migration, restore reviewed settings selectively. Test LAN, WAN, Wi-Fi, DNS and management access before routing one test device through Nikki. Keep extra firewall flow offloading disabled while testing NSS. Verify backup coverage and reinstall manually added packages on later upgrades.

## Credits and licensing

Based on [VIKINGYFY/immortalwrt](https://github.com/VIKINGYFY/immortalwrt/tree/main), with the [fightroad AX6 recipe](https://github.com/fightroad/AX6-OpenWRT) as a reference and [OpenWrt Nikki](https://github.com/nikkinikki-org/OpenWrt-nikki) for Mihomo integration. Thanks to the OpenWrt, ImmortalWrt and Qualcomm NSS communities. This is an independent community build.

The original recipe files are MIT licensed. Upstream code, packages and firmware blobs retain their respective licenses. Review redistribution and corresponding-source obligations before sharing built images.

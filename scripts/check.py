"""Validate a resolved build config in the source root before compiling."""
from pathlib import Path
import sys

required = """
apk-openssl openwrt-keyring dnsmasq-full ip-full firewall4
kmod-qca-nss-drv kmod-qca-nss-ecm kmod-qca-nss-dp kmod-qca-ssdk nss-firmware
kmod-qca-mcs kmod-pppol2tp
kmod-bonding kmod-qca-nss-drv-bridge-mgr kmod-qca-nss-drv-pppoe kmod-qca-nss-drv-vlan-mgr
kmod-ath11k-ahb ath11k-firmware-ipq8074-ddwrt ipq-wifi-redmi_ax6 uboot-envtools
nikki luci-app-nikki mihomo-meta yq kmod-inet-diag kmod-nft-socket kmod-nft-tproxy
kmod-tun kmod-dummy kmod-wireguard wireguard-tools luci-proto-wireguard
tailscale luci-app-tailscale-community luci-app-package-manager
ubus uhttpd-mod-ubus rpcd rpcd-mod-iwinfo rpcd-mod-file rpcd-mod-luci iwinfo zram-swap
""".split()
excluded = """
luci-app-openclash luci-app-passwall luci-app-passwall2 luci-app-homeproxy
luci-app-zerotier zerotier sing-box xray-core mihomo-alpha default-settings-chn
""".split()


def validate(config, profile):
    lines = set(config.splitlines())
    flags = ["TARGET_qualcommax_ipq807x_DEVICE_redmi_ax6-stock", "USE_APK",
             "TARGET_ROOTFS_SQUASHFS", "ATH11K_NSS_SUPPORT", "SIGNED_PACKAGES",
             "SIGN_EACH_PACKAGE", "NSS_DRV_WIFIOFFLOAD_ENABLE"]
    if profile == "all":
        flags.extend(["ALL_KMODS", "PACKAGE_kmod-tls"])
    wanted = {"CONFIG_" + key + "=y" for key in flags}
    wanted.update("CONFIG_PACKAGE_" + p + "=y" for p in required)
    forbidden = {"CONFIG_PACKAGE_" + p + "=y" for p in excluded}
    forbidden.update(["CONFIG_KERNEL_WERROR=y", "CONFIG_TARGET_MULTI_PROFILE=y",
                      "CONFIG_TARGET_qualcommax_ipq807x_DEVICE_redmi_ax6=y"])
    forbidden.update({"CONFIG_PACKAGE_kmod-ath10k-sdio=" + value for value in ("m", "y")})
    if profile == "selected":
        forbidden.add("CONFIG_ALL_KMODS=y")
    if wanted - lines or forbidden & lines:
        for item in sorted(wanted - lines):
            name = item.split("=")[0]
            print("Resolved:", next((s for s in lines if s.startswith(name+"=")), name+" disabled"))
        raise SystemExit(f"Missing: {sorted(wanted-lines)}. Forbidden: {sorted(forbidden&lines)}")
    for flag in ("y", "m"):
        print(f"kmod packages ({flag}):", sum(line.startswith("CONFIG_PACKAGE_kmod-")
                                            and line.endswith("=" + flag) for line in lines))
    if profile == "all" and "CONFIG_PACKAGE_kmod-veth=m" not in lines:
        raise SystemExit("Missing reference add-on kmod-veth")


if __name__ == "__main__":
    validate(Path(".config").read_text(), sys.argv[1])

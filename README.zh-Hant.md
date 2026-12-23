# Redmi AX6 NSS

[English](README.md) · [編譯紀錄](../../actions/workflows/build.yml) · [預發佈版本](../../releases)

這是適用於 Redmi AX6 的實驗性 ImmortalWrt 固件配置。倉庫只維護編譯腳本、套件選項和上游提交版本。備用核心模組會與同版固件一同打包，無須架設私人套件源。

**尚未實機驗證。** 僅適用於 `qualcommax/ipq807x` 的 `redmi_ax6-stock`，板型 ID 為 `redmi,ax6-stock`。預期環境是單一 102.25 MiB 大分區 rootfs 和相容的引導器。檔名含 stock 不能證明分區相容。請勿用於 AX6S、AX6000、其他分區配置或從原廠固件首次刷機。

## 編譯與自訂

1. Fork 後啟用 Actions，選擇 **Build Redmi AX6 NSS → Run workflow**。勾選 configure only 可先預覽最終配置。
2. `all` 嘗試編譯所有符合依賴的核心模組，`selected` 只額外編譯選定模組。實際產物以套件清單為準。只有勾選 release 才會從 main 發佈預覽版。公開倉庫的日誌和產物均可公開讀取。
3. 調整 [ax6.config](ax6.config) 的套件選項。`y` 預裝，`m` 編成獨立套件。更改必要功能時同步檢查 [驗證清單](scripts/check.py)。更新 [sources.lock](sources.lock) 時重新檢查設備樹、升級腳本、核心與套件依賴。
4. 本機可在 x86_64 Ubuntu 24.04 以一般用戶執行英文版的編譯命令。建議預留最少 50 GiB。套件安裝步驟需要 sudo，編譯本身毋須 root。

## 預裝功能

- Qualcomm NSS、ECM、ath11k NSS、firewall4、dnsmasq-full、zram。
- Nikki、穩定版 Mihomo 及 TUN、TPROXY 依賴。Nikki 預設停用，自行在本地配置訂閱和存取權限。
- Tailscale 及 LuCI 管理頁、WireGuard 工具。未配置登入、出口節點、子網路由或公網代理。
- LuCI、ubus、rpcd 監控組件。Home Assistant 帳戶及最小權限 ACL 要在本地建立。升級備份涵蓋 ACL 路徑和 Tailscale 狀態，請加密保管。

## 套件及升級

- 用 SHA256SUMS 核對檔案，保留同一輪的 sysupgrade 映像、版本紀錄、manifest、完整配置及 packages.tar.gz。可從 packages.txt 查找備用套件。
- 使用 APK 和簽名驗證。官方 Snapshot 的用戶空間套件會滾動更新，安裝前檢查依賴。首次啟動會從自動生成的列表移除平台核心源及無對應目錄的 Nikki 源。
- 需要模組時，在電腦解壓後把同一版的 APK 和必要依賴放到路由器暫存目錄，使用 apk add 一併安裝。不要混用舊 IPK、其他版本的核心模組或跳過簽名和依賴檢查。
- 刷機前核對板型、分區、引導環境和可用 UBI 空間。90 MiB 只是本專案的映像大小上限。備妥舊映像、加密備份及有線救援方案。以 `sysupgrade -l` 檢查備份，再用 `sysupgrade -T` 加實際映像路徑測試。遇到不符即停，切勿強刷或假設有雙分區回退。
- 首次遷移建議按項恢復設定，先驗證基本網絡、Wi-Fi、DNS 及監控，再以單一裝置測試分流。驗證 NSS 時關閉額外的防火牆流量分載。後續升級先檢查設定相容性，再補裝同版套件。

感謝 [VIKINGYFY](https://github.com/VIKINGYFY/immortalwrt/tree/main)、[fightroad](https://github.com/fightroad/AX6-OpenWRT)、[Nikki](https://github.com/nikkinikki-org/OpenWrt-nikki) 及相關開源社區。原創配置與腳本採 MIT 授權。各上游源碼、套件和韌體仍按原授權條款使用，重新發布前請核對授權及提供對應源碼的要求。

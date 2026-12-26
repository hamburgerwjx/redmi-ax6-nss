# Redmi AX6 NSS

[English](README.md) · [編譯紀錄](../../actions/workflows/build.yml) · [預發佈版本](../../releases)

這是適用於 Redmi AX6 的實驗性 ImmortalWrt 固件配置。倉庫只維護編譯腳本、套件選項和上游提交版本。備用核心模組會與同版固件一同打包，無須架設私人套件源。

**尚未實機驗證。** 僅適用於 `qualcommax/ipq807x` 的 `redmi_ax6-stock`，板型 ID 為 `redmi,ax6-stock`。上游設備樹使用裝置提供的分區表。請核對引導器、UBI 布局和 rootfs 可用空間，不能只按機型或檔名判斷相容性。請勿用於 AX6S、AX6000、其他分區配置或從原廠固件首次刷機。

## 首次使用有線網絡登入

兩個模式在乾淨安裝時均會停用新建的 Wi-Fi 存取點，且不預設無線密碼。用網線連接 LAN 埠，透過 DHCP 取得位址，開啟路由器管理頁（通常是 `http://192.168.1.1`）。先設定 root 密碼，再為各頻段設定所在地區、SSID、加密方式及專用密碼，最後啟用 Wi-Fi。

[編譯腳本](scripts/wifi.py) 會調整鎖定版本的 `wifi-scripts` 內的新介面範本，保留上游辨識到的既有無線設定。升級後請核對兩個頻段。若另行安裝上游原版 `wifi-scripts`，日後新建介面時可能恢復上游預設。編譯完成後會檢查最終 SquashFS 映像中的無線設定產生程式。

## 編譯與自訂

1. Fork 後啟用 Actions，選擇 **Build Redmi AX6 NSS → Run workflow**。勾選 configure only 可先預覽最終配置。
2. 預設的 [all](all.config) 會編譯固件和符合依賴的備用核心模組，排除其他無線網卡的選用驅動。選用 [selected](selected.config) 則僅編譯板型、配置選取的套件及其依賴。編譯前會確認有相容性問題的 ath10k SDIO 已停用且 ath11k NSS 仍啟用。實際產物以套件清單為準。只有勾選 release 才會從 main 發佈預覽版。公開倉庫的日誌和產物均可公開讀取。
3. 在 [ax6.config](ax6.config) 調整兩個模式共用的預裝套件。每次執行 `all` 都會先展開 `selected`，在編譯前確認兩者的預裝套件清單一致。`y` 預裝，`m` 編成獨立套件。更改必要功能時同步檢查 [驗證清單](scripts/check.py)。更新 [sources.lock](sources.lock) 時重新檢查設備樹、升級腳本、核心與套件依賴。
4. 本機可在 x86_64 Ubuntu 24.04 以一般用戶執行英文版的編譯命令。直接執行 `scripts/prepare.sh` 預設採用 `all`，也可用 `scripts/prepare.sh selected` 切換模式。建議預留最少 50 GiB。套件安裝步驟需要 sudo，編譯本身毋須 root。

## 預裝功能

- Qualcomm NSS、ECM、ath11k NSS、firewall4、dnsmasq-full、zram。
- Nikki、穩定版 Mihomo 及 TUN、TPROXY 依賴。Nikki 預設停用，自行在本地配置訂閱和存取權限。
- Tailscale 及 LuCI 管理頁、WireGuard 工具。未配置登入、出口節點、子網路由或公網代理。
- 兩個模式均包含核心 TLS（`kmod-tls`）、QCA 多播監聽（`kmod-qca-mcs`）及 PPP over L2TP 核心支援（`kmod-pppol2tp`）。啟用 L2TP 服務仍需額外軟件及設定。
- LuCI、ubus 和 rpcd 組件。請將設備的存取規則與登入資料保留在本地。

## 比較板型預設套件

只執行 configure only 也可以下載 `config-*` 產物。`board-default.config` 使用相同版本的源碼和套件源，僅選取 AX6 板型。可對照板型預設的 `packages-default.txt` 和所選模式的 `packages-profile.txt`，或直接查閱新增的 `packages-added.txt` 和移除的 `packages-removed.txt`。清單列出展開依賴後標為 `y` 的套件。映像實際預裝內容以編譯後的 manifest 為準。

## 套件及升級

- 用 SHA256SUMS 核對檔案，保留同一輪的 sysupgrade 映像、版本紀錄、manifest、完整配置及 packages.tar.gz。可從 packages.txt 查找備用套件。
- 使用 APK 和簽名驗證。官方 Snapshot 的用戶空間套件會滾動更新，安裝前檢查依賴。首次啟動會從自動生成的列表移除平台核心源及無對應目錄的 Nikki 源。
- 需要模組時，在電腦解壓後把同一版的 APK 和必要依賴放到路由器暫存目錄，使用 apk add 一併安裝。不要混用舊 IPK、其他版本的核心模組或跳過簽名和依賴檢查。
- 刷機前核對板型、分區、引導環境和可用 UBI 空間。90 MiB 只是本專案的映像大小上限。備妥舊映像、加密備份及有線救援方案。以 `sysupgrade -l` 檢查備份，再用 `sysupgrade -T` 加實際映像路徑測試。遇到不符即停，切勿強刷或假設有雙分區回退。
- 實機驗證應包括有線網絡、雙頻 Wi-Fi、DHCP、DNS 和 NSS 計數器。避免同時啟用多套流量分載。已安裝套件不代表加速生效。

感謝 [VIKINGYFY](https://github.com/VIKINGYFY/immortalwrt/tree/main)、[fightroad](https://github.com/fightroad/AX6-OpenWRT)、[Nikki](https://github.com/nikkinikki-org/OpenWrt-nikki) 及相關開源社區。原創配置與腳本採 MIT 授權。各上游源碼、套件和韌體仍按原授權條款使用，重新發布前請核對授權及提供對應源碼的要求。

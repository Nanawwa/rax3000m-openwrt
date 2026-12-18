# CMCC RAX3000M NAND OpenWrt

面向 **CMCC RAX3000M NAND 版**的 OpenWrt 固件构建与发布项目。OpenWrt 与 Argon 主题按稳定版本固定提交，由 GitHub Actions 自动构建、发布并检查更新。

[![RAX3000M NAND build](https://github.com/Nanawwa/rax3000m-openwrt/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/Nanawwa/rax3000m-openwrt/actions/workflows/build.yml)
[![Latest release](https://img.shields.io/github/v/release/Nanawwa/rax3000m-openwrt)](https://github.com/Nanawwa/rax3000m-openwrt/releases/latest)
[![License](https://img.shields.io/github/license/Nanawwa/rax3000m-openwrt)](LICENSE)

## 直接下载

进入 [Releases](https://github.com/Nanawwa/rax3000m-openwrt/releases/latest) 下载最新成功构建。每次发布同时提供系统升级镜像、恢复镜像、DDR3/DDR4 NAND 启动组件、软件包清单、构建配置、指南和 `SHA256SUMS`。

## 固件功能

| 范围 | 配置 |
| --- | --- |
| 管理界面 | 完整 LuCI 网络、无线、状态和系统页面，简体中文，Argon 主题 |
| 双 WAN | 校园网有线 WAN 与 U30 Air USB CDC-ECM，mwan3 IPv4 连接级均衡和故障切换 |
| 远程与唤醒 | Tailscale、LuCI WoL、`etherwake`，UU Remote WOL 可独立安装 |
| 网络工具 | IPv6 客户端/服务端软件包、nlbwmon 流量统计、UPnP 软件包（默认不启用） |
| 性能 | Packet Steering、BBR 与 FQ-PIE 支持；双 WAN 策略路由下关闭软硬件 Flow Offloading |
| 可选功能 | AdGuardHome 和 OpenClash 不放入基础镜像，按需另行安装和验证 |

基础镜像显式包含简体中文基础语言包以及 Argon、Firewall、mwan3、nlbwmon、UPnP、WoL 的中文包，并在构建门禁中核对 manifest。

## 实测网络布局

- RAX3000M 专用 WAN 口连接校园上游路由器，由上游路由器自动完成认证并通过 DHCP 提供网络。
- U30 Air 通过 USB CDC-ECM 共享移动网络。在已验证的设备组合上，接口为 `eth2`，由 DHCP 获取地址。
- `LAN1`、`LAN2`、`LAN3` 和 Wi-Fi 保留在 LAN。LAN3 可连接 Debian 主机。
- 两路 WAN 使用 mwan3 等权策略分配新建 IPv4 连接，故障时清理连接跟踪并把流量回切到可用 WAN，U30 Air 重新接入后需通过公网探测才会重新启用。单条连接仍由其中一条 WAN 承载。
- 两条上游当前均未向路由器提供可用 IPv6 地址或委派前缀。因此镜像包含 IPv6 软件支持，但当前实测环境没有双 WAN IPv6 接入或 IPv6 均衡。
- 这属于连接级负载均衡，不会把一条 TCP 连接拆成两路相加。需要单连接聚合时，远端也必须支持多路径协议或聚合服务。

## 自动构建与发布

- **自动构建**：推送 `main`、手动运行 `RAX3000M NAND cloud build`，或每月定时构建都会执行完整编译和产物检查。
- **自动发布**：构建成功后自动创建 GitHub Release，标签为 `v25.12.6-r<构建编号>`。发布前会重新校验 `SHA256SUMS`；同一次运行的 Actions artifact 仍保留 30 天。
- **只构建不发布**：手动运行 `RAX3000M NAND cloud build` 时关闭 `publish_release` 选项即可。
- **上游同步**：`Sync upstream releases` 工作流每天 03:17 UTC（北京时间 11:17）检查 OpenWrt 稳定版和 Argon 最新稳定版。发现新版本后，更新 `.github/upstream.env` 中的标签与提交、以 `Nanawwa` 身份提交并推送，再自动触发一次构建和发布。
- **可控范围**：OpenWrt 自动更新只跟踪 `.github/upstream.env` 中 `OPENWRT_RELEASE_SERIES` 指定的稳定系列（当前为 `25.12`），不会引用预发布版本；切换主线系列时手动修改该值。Argon 只取正式 release，并固定到对应提交。

每次发布和 artifact 包含：

- NAND `squashfs-sysupgrade.itb`
- `initramfs-recovery.itb`
- DDR3 和 DDR4 NAND preloader 与 FIP 文件
- 软件包 manifest、`config.buildinfo`、`feeds.buildinfo`
- 安装调优说明与 `SHA256SUMS`

同一构建中的启动组件是不同内存版本的候选文件。请先确认设备硬件和 DDR 类型。常规升级只使用 sysupgrade 镜像。

## 构建来源

- OpenWrt 源码与 Argon 主题的标签、提交统一记录在 [`.github/upstream.env`](.github/upstream.env)。
- 本仓库维护设备配置、网络初始化、mwan3 策略、GitHub Actions 构建与发布工作流，以及上游稳定版同步脚本。
- Actions 直接检出本仓库和上游源码，不依赖另一份个人配置仓库，也不需要额外的个人访问令牌。
- 工作流使用 `actions/checkout`、`actions/upload-artifact` 和 `actions/download-artifact` 的当前主版本，并以仓库内置 `GITHUB_TOKEN` 执行发布和同步。

## 刷机前请阅读

请先阅读[安装与调优指南](docs/INSTALL-AND-TUNING.md)和[NAND 刷机说明](Flash-NAND/README.md)。确认机器为 NAND 版，并从同一次成功构建或 Release 中下载所有需要的文件。刷写 preloader、FIP 或恢复镜像前，必须按设备专用恢复流程确认硬件版本和内存类型。

## 许可

本项目采用 [MIT License](LICENSE)。OpenWrt、Argon 主题及第三方软件包遵循各自仓库的许可协议。

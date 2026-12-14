# CMCC RAX3000M NAND OpenWrt

面向 **CMCC RAX3000M NAND 版**的 OpenWrt 固件构建项目。构建由 GitHub Actions 执行，成功后自动发布 GitHub Release，附带系统升级镜像、恢复镜像、NAND 启动组件、软件包清单和校验文件。

[![RAX3000M NAND firmware](https://github.com/Nanawwa/rax3000m-openwrt/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/Nanawwa/rax3000m-openwrt/actions/workflows/build.yml)

## 固件功能

| 范围 | 配置 |
| --- | --- |
| 管理界面 | 完整 LuCI 网络、无线、状态和系统页面，简体中文，Argon 主题 |
| 双 WAN | 校园网有线 WAN 与 U30 Air USB CDC-ECM，mwan3 IPv4 连接级均衡和故障切换 |
| 远程与唤醒 | Tailscale、LuCI WoL、`etherwake`，UU Remote WOL 可独立安装 |
| 网络工具 | IPv6 客户端/服务端软件包、nlbwmon 流量统计、UPnP 软件包（默认不启用） |
| 性能 | Packet Steering、BBR 与 FQ-PIE 支持；双 WAN 策略路由下关闭软硬件 Flow Offloading |
| 可选功能 | AdGuardHome 和 OpenClash 不放入基础镜像，按需另行安装和验证 |

## 实测网络布局

- RAX3000M 专用 WAN 口连接校园上游路由器，由上游路由器自动完成认证并通过 DHCP 提供网络。
- U30 Air 通过 USB CDC-ECM 共享移动网络。在已验证的设备组合上，接口为 `eth2`，由 DHCP 获取地址。
- `LAN1`、`LAN2`、`LAN3` 和 Wi-Fi 保留在 LAN。LAN3 可连接 Debian 主机。
- 两路 WAN 使用 mwan3 等权策略分配新建 IPv4 连接，并在链路探测失败时停止分配新连接。单条连接仍由其中一条 WAN 承载。
- 两条上游当前均未向路由器提供可用 IPv6 地址或委派前缀。因此镜像包含 IPv6 软件支持，但当前实测环境没有双 WAN IPv6 接入或 IPv6 均衡。
- 这属于连接级负载均衡，不会把一条 TCP 连接拆成两路相加。需要单连接聚合时，远端也必须支持多路径协议或聚合服务。

## GitHub 云构建

推送到 `main` 或在 **Actions** 页面手动运行 **RAX3000M NAND cloud build**，会使用工作流中固定的 OpenWrt 提交。每周一 UTC 04:23 的定时任务会读取 OpenWrt `main` 最新提交并构建。每次构建验证通过后，工作流会创建带唯一标签的 GitHub Release，并将完整固件文件作为 Release 附件发布。定时构建可用于跟进上游源码更新。

每次成功构建也会上传一个保留 30 天的 Actions artifact，其中包含：

- NAND `squashfs-sysupgrade.itb`
- `initramfs-recovery.itb`
- DDR3 和 DDR4 NAND preloader 与 FIP 文件
- 软件包 manifest、`config.buildinfo`、`feeds.buildinfo`
- 安装调优说明与 `SHA256SUMS`

同一构建中的启动组件是不同内存版本的候选文件。请先确认设备硬件和 DDR 类型。常规升级只使用 sysupgrade 镜像。

## 构建来源

- 推送和手动构建使用工作流中固定的 OpenWrt 源码提交。定时构建自动解析并记录上游 `main` 的提交。
- Argon 主题固定到 `v3.2.1`。
- 本仓库维护设备配置、网络初始化、mwan3 策略和 GitHub Actions 工作流。
- Actions 直接检出本仓库和上游源码，不依赖另一份个人配置仓库，也不需要额外的个人访问令牌。

## 刷机前请阅读

请先阅读[安装与调优指南](docs/INSTALL-AND-TUNING.md)和[NAND 刷机说明](Flash-NAND/README.md)。确认机器为 NAND 版，并从同一次成功构建中下载所有需要的文件。刷写 preloader、FIP 或恢复镜像前，必须按设备专用恢复流程确认硬件版本和内存类型。

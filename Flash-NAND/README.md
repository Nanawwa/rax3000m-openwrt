# RAX3000M NAND 刷机说明

本页只适用于 CMCC RAX3000M NAND 版。请先阅读[安装与调优指南](../docs/INSTALL-AND-TUNING.md)，并确认 NAND 型号、设备硬件版本和 DDR 类型。

## 已运行兼容 OpenWrt

从同一 GitHub Release（或 Actions artifact）下载 `squashfs-sysupgrade.itb` 和 `SHA256SUMS`，先执行：

```sh
sha256sum -c SHA256SUMS
```

通过校验后，在 LuCI 系统升级页面上传镜像。命令行升级前先上传到 `/tmp` 并检查：

```sh
sysupgrade -T /tmp/openwrt-mediatek-filogic-cmcc_rax3000m-squashfs-sysupgrade.itb
```

仅在检查成功并确认文件型号正确后执行升级。首次安装或更换分区布局不属于普通 sysupgrade。

## 原厂系统首次安装或恢复

同一个构建 artifact 还包含 `initramfs-recovery.itb` 以及 DDR3、DDR4 对应的 NAND preloader/FIP 候选文件。它们不是一套连续刷入的升级文件。首次安装应使用适用于设备具体硬件和 U-Boot 版本的 NAND 恢复流程，并先确认 DRAM 类型、NAND 分区表和校准数据备份。

不要在未核实 DDR 类型时刷写 preloader 或 FIP。不要把 NAND 启动文件用于 eMMC。不要使用本页的 sysupgrade 镜像直接覆盖原厂启动链。恢复流程和分区写入方法应以设备对应版本的维护文档为准。

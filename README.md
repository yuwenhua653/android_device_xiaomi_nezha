# Xiaomi 17 Ultra (nezha)

Evolution X 设备树，源码路径为 `device/xiaomi/nezha`。

| 项目 | 配置 |
| --- | --- |
| 产品 | `lineage_nezha` |
| 平台 | Qualcomm SM8850 (canoe) |
| 原厂底包 | `OS4.0.7.0.XPACNXM` |
| 默认内核 | OSS，内核、DTB、DTBO 和模块均从源码构建 |
| 模块分区 | `system_dlkm` 和 `vendor_dlkm` 均使用 EROFS |

## 同步源码

在已有的 Evolution X 源码树中，保留 `device/xiaomi/sm8850-common`、`hardware/xiaomi`、`vendor/xiaomi/{sm8850-common,nezha}` 和配套的 `device/xiaomi/nezha-miuicamera`、`vendor/xiaomi/nezha-miuicamera`。

[evolution.dependencies](evolution.dependencies) 声明了三个 OSS 内核仓库，均跟踪 `nazha` 分支。设备代号和产品名仍使用 `nezha`。与其他 SM8850 机型共用工作区时，先用 `repo manifest -o -` 核对三个内核路径，每个路径只登记一次。

```sh
python3 vendor/lineage/build/tools/roomservice.py lineage_nezha true
repo sync -c -j3 kernel/xiaomi/sm8850 kernel/xiaomi/sm8850-modules kernel/xiaomi/sm8850-devicetrees
```

## 构建

在 ROM 源码根目录执行以下命令。示例使用 `cp2a`，请与当前 ROM 的 release 保持一致。

```sh
unset TARGET_FORCE_PREBUILT_KERNEL OUT_DIR_COMMON_BASE
export OUT_DIR=out_nezha_oss
source build/envsetup.sh
lunch lineage_nezha-cp2a-userdebug
m -j4 bootimage vendorbootimage dtboimage recoveryimage system_dlkmimage vendor_dlkmimage
```

产物位于 `$OUT_DIR/target/product/nezha/`。完整 OTA 使用同一环境执行 `m -j4 otapackage`。

`vendor_boot.img` 使用同一次构建生成的 12 个合并基树。`dtbo.img` 的两个板级覆盖按 [dtbo.cfg](configs/dtbo.cfg) 的顺序打包。设备有独立的 A/B recovery 分区，恢复模式使用 `boot.img` 中的内核。

## 原厂内核对照构建

仅当需要复现 407 预编译基线时，准备 `device/xiaomi/nezha-kernel` 和 `device/xiaomi/nezha-headers`，在 `lunch` 前设置 `export TARGET_FORCE_PREBUILT_KERNEL=true`，并使用独立的输出目录。切回 OSS 时执行 `unset TARGET_FORCE_PREBUILT_KERNEL` 并重新 `lunch`。

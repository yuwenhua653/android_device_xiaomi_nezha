# Xiaomi 17 Ultra（nezha）

本设备树用于 Evolution X 的 `lineage_nezha` 产品，配套底包为国行 `OS4.0.7.0.XPACNXM`。这一版类原生系统已用 407 预编译内核开机。默认构建从源码生成 6.12.118 内核、设备树和内核模块。

## 同步源码

设备依赖通过 Evolution X 的 `evolution.dependencies` 声明。三个仓库都跟踪 `nazha` 分支，放在 `kernel/xiaomi/sm8850`、`kernel/xiaomi/sm8850-modules` 和 `kernel/xiaomi/sm8850-devicetrees`。

在登记了 17U 设备树的 ROM 工作区，从源码根目录同步：

```sh
python3 vendor/lineage/build/tools/roomservice.py lineage_nezha true
repo sync -c -j3 kernel/xiaomi/sm8850 kernel/xiaomi/sm8850-modules kernel/xiaomi/sm8850-devicetrees
```

从 K90PM 等已有工作区切换时，先运行 `repo manifest -o -` 核对三个路径的现有登记。可以直接更新登记这些路径的 local manifest，也可以把内核仓的 `android/nezha-native/manifest.xml` 放到 `.repo/local_manifests/`，并让它按文件名排在所有登记这三个路径的清单之后。后加载的清单再次添加同一路径时，repo 会报 `duplicate path`。再次运行 `repo manifest -o -`，确认三个路径各出现一次并指向 Xiaomi 仓库的 `nazha` 分支，再将旧工作树移到 ROM 根目录之外并同步。`repo manifest -r` 可以导出实际检出的提交。

部分 407 工作区使用的 `frameworks/base/packages/SystemUI/Android.bp` 仍引用 `axquicklook-client`。如果 Soong 报缺少这个模块，将 `Evolution-X/packages_services_AxQuickLook` 的 `cnb` 提交 `8499db252757d86d348a406eaae1f325ba4926f0` 同步到 `packages/services/AxQuickLook`。已在 SystemUI 移除该依赖的版本只需同步三个内核仓库。

同一批 407 平台源码中，旧版 `packages/apps/Sandbox/Android.bp` 还在 `required` 里声明了 `AppLocker`。这个 target 由 `Evolution-X/packages_apps_AppLocker` 提供，原路径是 `packages/apps/AppLocker`。已登记这个项目的工作区沿用 manifest 的提交。对于使用 `ax_sandbox_shared` 并缺少该项目的版本，可登记 `cnb` 提交 `24f332ca1c43f2591c8c644ef788cfd74f4adbfe`，然后执行 `repo sync --no-manifest-update -c -j1 packages/apps/AppLocker`。独立应用及其特权权限清单由同一份 `Android.bp` 定义。新版 Sandbox 已集成解锁界面，是否需要单独同步可以按本地 `required` 判断。

## 编译内核和 recovery 镜像

在原来成功构建 407 的 ROM 环境里，用同一个 release 执行 `lunch`。从 ROM 根目录使用相对输出路径 `out_nezha_oss`，Soong 和内核会写入同一个目录。下面的 `cp2a` 请按该 ROM 实际使用的 release 填写。

```sh
unset TARGET_FORCE_PREBUILT_KERNEL OUT_DIR_COMMON_BASE
export OUT_DIR=out_nezha_oss
source build/envsetup.sh
lunch lineage_nezha-cp2a-userdebug
m -j4 bootimage vendorbootimage dtboimage recoveryimage system_dlkmimage vendor_dlkmimage
```

产物在 `$OUT_DIR/target/product/nezha/`。启动镜像取本次内核的 `Image`，v4 `vendor_boot.img` 使用同一次设备树编译的 12 个合并基树，`dtbo.img` 依次打入 SG/Whale 和 Canoe 两个板级覆盖。首阶段、recovery 和两个 DLKM 使用配套模块清单。两套 DLKM 使用 EROFS。

17U 有独立的 A/B `recovery` 分区。`recoveryimage` 生成带 fastbootd 的 `recovery.img`，恢复模式使用 `boot.img` 中的内核。其余五个镜像已编好时，在同一 `lunch` 和 `OUT_DIR` 下执行 `m -j4 recoveryimage` 即可补编。

`system_dlkm` 和 `vendor_dlkm` 是 `super` 中的逻辑分区。从 bootloader fastboot 执行 `fastboot reboot fastboot`，等手机重新连接，再执行 `fastboot getvar is-userspace`。返回 `yes` 后即可在 fastbootd 刷写这两个分区。

## 回到已开机的 407 基线

保留已上传的 `device/xiaomi/nezha-kernel` 和 `device/xiaomi/nezha-headers`。在 `lunch` 前设置 `export TARGET_FORCE_PREBUILT_KERNEL=true` 并选用原来的 407 输出目录，即可用同一产品重建原厂内核、DTB、DTBO 和模块的组合。下次切回源码时先执行 `unset TARGET_FORCE_PREBUILT_KERNEL`。

# Xiaomi 17 Ultra（nezha）

本设备树用于 Evolution X 的 `lineage_nezha` 产品，配套底包为国行 `OS4.0.7.0.XPACNXM`。这一版类原生系统已用 407 预编译内核开机。默认构建从源码生成 6.12.118 内核、设备树和内核模块。

## 同步源码

设备依赖通过 Evolution X 的 `evolution.dependencies` 声明。三个仓库都跟踪 `nazha` 分支，放在 `kernel/xiaomi/sm8850`、`kernel/xiaomi/sm8850-modules` 和 `kernel/xiaomi/sm8850-devicetrees`。

在登记了 17U 设备树的 ROM 工作区，从源码根目录同步：

```sh
python3 vendor/lineage/build/tools/roomservice.py lineage_nezha true
repo sync -c -j3 kernel/xiaomi/sm8850 kernel/xiaomi/sm8850-modules kernel/xiaomi/sm8850-devicetrees
```

从其他机型切换时，先用内核仓的 `android/nezha-native/manifest.xml` 替换旧的 17U local manifest，再同步这三个路径。该 manifest 使用 `remove-project` 按路径替换已有项目。构建时使用的固定提交可通过 `repo manifest -r` 导出。

## 编译内核分区

在原来成功构建 407 的 ROM 环境里，用同一个 release 执行 `lunch`。从 ROM 根目录使用相对输出路径 `out_nezha_oss`，Soong 和内核会写入同一个目录。下面的 `cp2a` 请按该 ROM 实际使用的 release 填写。

```sh
unset TARGET_FORCE_PREBUILT_KERNEL OUT_DIR_COMMON_BASE
export OUT_DIR=out_nezha_oss
source build/envsetup.sh
lunch lineage_nezha-cp2a-userdebug
m -j4 bootimage vendorbootimage dtboimage system_dlkmimage vendor_dlkmimage
```

产物在 `$OUT_DIR/target/product/nezha/`。启动镜像取本次内核的 `Image`，v4 `vendor_boot.img` 使用同一次设备树编译的 12 个合并基树，`dtbo.img` 依次打入 SG/Whale 和 Canoe 两个板级覆盖。首阶段、recovery 和两个 DLKM 使用配套模块清单。两套 DLKM 使用 EROFS。

## 回到已开机的 407 基线

保留已上传的 `device/xiaomi/nezha-kernel` 和 `device/xiaomi/nezha-headers`。在 `lunch` 前设置 `export TARGET_FORCE_PREBUILT_KERNEL=true` 并选用原来的 407 输出目录，即可用同一产品重建原厂内核、DTB、DTBO 和模块的组合。下次切回源码时先执行 `unset TARGET_FORCE_PREBUILT_KERNEL`。

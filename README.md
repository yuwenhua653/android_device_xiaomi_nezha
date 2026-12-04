# Xiaomi 17 Ultra（nezha）

本设备树用于 Evolution X 的 `lineage_nezha` 产品，配套底包为国行 `OS4.0.7.0.XPACNXM`。这一版类原生系统已用 407 预编译内核开机。默认构建从源码生成 6.12.118 内核、设备树和内核模块。

## 同步源码

三个 `nazha` 内核项目固定在 `evolution.dependencies`。17 Ultra 使用独立目录 `kernel/xiaomi/nezha/`，里面的 `sm8850`、`sm8850-modules` 和 `sm8850-devicetrees` 分别提供内核、外部模块和设备树。该布局可以与已有的 myron 内核共用同一套 ROM 源码。

在编过国行 407 的 ROM 根目录运行：

```sh
python3 device/xiaomi/nezha/tools/sync-oss-kernel.py
```

工具检查合并后的 repo manifest，只为 17U 的三个目标路径补充登记、同步或复用 checkout，并逐个核对 HEAD。原先直接复制到工作区的 407 设备树和已接入旧公共路径的设备树，可以通过独立同步包升级，也可以从新的设备仓 checkout 运行：

```sh
src=$(mktemp -d)
git clone --depth=1 --branch nazha https://github.com/yuwenhua653/android_device_xiaomi_nezha.git "$src" &&
    python3 "$src/tools/sync-oss-kernel.py"
```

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

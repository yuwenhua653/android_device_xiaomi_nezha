# Xiaomi 17 Ultra（nezha）

本设备树用于 Evolution X 的 `lineage_nezha` 产品，配套底包为国行 `OS4.0.7.0.XPACNXM`。这一版类原生系统已用 407 预编译内核开机。默认构建从源码生成 6.12.118 内核、设备树和内核模块。

## 同步源码

设备仓库使用 `nazha` 分支。根目录的 `evolution.dependencies` 记录三个内核仓库的版本和安装位置。已有设备树登记在 local manifest 中时，在 ROM 根目录执行：

```sh
python3 vendor/lineage/build/tools/roomservice.py lineage_nezha true
```

如果同一工作区也编译 myron，请先检查 local manifest 中这三个路径使用的 revision。roomservice 会沿用已经登记的同名路径。要保留另一台机型的 checkout，可在独立的 nezha 工作区编译。

如果 407 设备目录是直接复制到 ROM 的，并未登记在 local manifest，先把本仓库的这次改动应用到该目录，再在 local manifest 按 `evolution.dependencies` 登记三个内核项目，使用其中的路径和 revision 执行 `repo sync`。

## 编译内核分区

在原来成功构建 407 的 ROM 环境里，用同一个 release 执行 `lunch`。源码构建使用独立的绝对输出路径。下面的 `cp2a` 请按该 ROM 实际使用的 release 填写。

```sh
unset TARGET_FORCE_PREBUILT_KERNEL OUT_DIR_COMMON_BASE
export OUT_DIR="$PWD/out_nezha_oss"
source build/envsetup.sh
lunch lineage_nezha-cp2a-userdebug
m -j4 bootimage vendorbootimage dtboimage system_dlkmimage vendor_dlkmimage
```

产物在 `$OUT_DIR/target/product/nezha/`。启动镜像取本次内核的 `Image`，v4 `vendor_boot.img` 使用同一次设备树编译的 12 个合并基树，`dtbo.img` 依次打入 SG/Whale 和 Canoe 两个板级覆盖。首阶段、recovery 和两个 DLKM 使用配套模块清单。两套 DLKM 使用 EROFS。

## 回到已开机的 407 基线

保留已上传的 `device/xiaomi/nezha-kernel` 和 `device/xiaomi/nezha-headers`。在 `lunch` 前设置 `export TARGET_FORCE_PREBUILT_KERNEL=true` 并选用原来的 407 输出目录，即可用同一产品重建原厂内核、DTB、DTBO 和模块的组合。下次切回源码时先执行 `unset TARGET_FORCE_PREBUILT_KERNEL`。

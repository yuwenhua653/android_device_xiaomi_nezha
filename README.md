# Xiaomi 17 Ultra（nezha）

本设备树用于 Evolution X 的 `lineage_nezha` 产品，配套底包为国行 `OS4.0.7.0.XPACNXM`。这一版类原生系统已用 407 预编译内核开机。默认构建从源码生成 6.12.118 内核、设备树和内核模块。

## 同步源码

设备仓库使用 `nazha` 分支。`evolution.dependencies` 记录三个内核仓库的路径和固定版本。在已编过 407 的 ROM 根目录运行：

```sh
python3 device/xiaomi/nezha/tools/sync-oss-kernel.py
```

工具直接读取设备目录，并检查 `repo manifest` 的合并结果。缺少的内核项目会登记到 `.repo/local_manifests/zz-nezha-oss-kernel.xml`，随后仅同步所需项目并核对三个 HEAD。已有 myron 映射或有冲突的工作树会显示具体路径。

如果本地仍是上传时的 407 设备树，可从临时 checkout 运行同一个工具。它先检查接入补丁能否应用，核对内核版本后再更新本地的六个构建文件。其他设备改动保留在原目录。

```sh
src=$(mktemp -d)
git clone --depth=3 --branch nazha https://github.com/yuwenhua653/android_device_xiaomi_nezha.git "$src" &&
    python3 "$src/tools/sync-oss-kernel.py"
```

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

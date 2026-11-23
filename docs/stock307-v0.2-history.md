# Xiaomi 17 Ultra / nezha — LOS 24 设备树草稿 v0.2

**仍在适配：未全量编译，未实机验证，不可当作可刷入成品。**

本仓库应克隆到 LOS 源码的 `device/xiaomi/nezha`。目录根部直接包含 BoardConfig.mk、device.mk、产品定义和提取脚本。

## 本次实际完成

基于用户提供的原厂 `OS3.0.307.0.WPACNXM` OTA，使用 HTTP 分段读取取得必要数据，没有下载整份 10,152,915,960 字节 ZIP。

- 完整提取并核对 OTA 分区 SHA-256：boot、init_boot、vendor_boot、dtbo、system_dlkm、vendor_dlkm、vbmeta、vbmeta_system。
- 解析原厂 vendor_boot ramdisk、DTB、启动参数与模块加载列表。
- 提取原厂 vendor / odm 属性及完整目录清单（3908 / 3057 项）；较大 EROFS 分区通过按需读取获取元数据，并非完整 vendor / odm 镜像已下载。
- 修正 DTBO 为 23,068,672 字节（22 MiB）；第三方 LOS 包的 32 MiB 数据仅保留为历史证据。
- 将动态分区组上限改为原厂 OTA 的 15,290,335,232 字节。super 总容量仍引用第三方 LOS 的 15,300,820,992 字节，尚未读取实机 GPT。
- 保留原厂 system_dlkm 的内核版本目录；未套用第三方 LOS 的平铺结构。
- 使用原厂 boot 的 AVB 补丁日期 2026-02-01；原厂系统层声明为 2026-05-01，不能混为一谈。
- 原厂 ODM 型号声明和第三方 LOS 不同，产品显示名暂用 Xiaomi 17 Ultra，未假定 SKU 完全一致。

## 关键限制

`proprietary-files.txt` 仍未完成。`proprietary-files.candidates.txt` 是从已取得的原厂目录清单排除 common 源路径后生成的候选列表，没有自动加入构建。目录清单和候选文件只是审计输入，**不能直接作为可用 vendor 提取清单**。common 的 Android 接口修补也尚未针对原厂 Android 16 blobs 全部验证。

还缺：完整 blob 依赖和 ELF 审计、匹配内核头文件、配套 Qualcomm/Xiaomi 仓库、机型服务和资源覆盖、VINTF/SELinux 适配、编译与实机验证。第三方 LOS 中的 DSP、灯光、蓝牙音频和相机专用修改尚未全部还原。

common 固定为 `lolipuru/android_device_xiaomi_sm8850-common` 的提交 `8c56273ba731f8052839be485f6372ae424b0a46`。`common-manifest-fragment.xml` 只是片段，不是完整构建清单。

## 从原厂 OTA 再现内核输入

Linux、Python 3.11+，并安装系统 liblz4 和提供 fsck.erofs 的 erofs-utils。下列工具只操作本地文件，不连接或刷写手机。

```bash
python3 tools/extract_stock_ota.py /path/to/stock307.zip /path/to/new-stock-images
python3 tools/prepare_prebuilts.py /path/to/new-stock-images /path/to/new-nezha-kernel
```

第一步默认提取六个启动及模块分区，验证每个操作和最终分区 SHA-256。第二步只接受本次已核实的 307 分区哈希，生成 kernel、dtb、dtbo、vendor_ramdisk、vendor_dlkm 和 system_dlkm。将第二步输出放到 LOS 的 `device/xiaomi/nezha-kernel`。匹配的 kernel headers 不包含在内。

如果要额外提取 vendor、odm、system_ext：

```bash
python3 tools/extract_stock_ota.py /path/to/stock307.zip /path/to/new-vendor-images --partitions vendor odm system_ext
```

输出目录必须不存在。脚本支持本次 OTA 中出现的 full-payload 操作；不支持差分 OTA。提取哈希校验不等于 OEM 签名认证。

## 证据与验证

- `evidence/stock307/`：原厂属性、启动参数、模块计数、AVB 描述和验证过的镜像哈希。
- `evidence/stock307-manifest.json`：整个 OTA 的分区尺寸及清单哈希；未提取的分区仅是清单记录。
- `docs/reference-los-v0.1.md`：上一版基于第三方 LOS 的历史分析；其中原有操作说明不代表 v0.2 的默认输入。
- `evidence/boot-evidence.json` 等上层旧文件仍为第三方 LOS 证据，不应与 stock307 子目录混用。

原厂内核提取脚本已在上述六个实际镜像上运行成功（430 个 ramdisk 模块、381 个 vendor 模块、103 个 system 模块）。本地 OTA 提取脚本已对真实 OTA 的 DTBO 数据再提取并匹配最终哈希。Python 语法和 XML 可解析性检查不等于 Android 构建通过。

仓库不包含整个 ROM、镜像、内核模块或登录凭据。fstab 保留原有许可；原创工具和配置使用各文件的 SPDX 标记。

common 的 1474 个 vendor 源路径中有 4 个未在原厂清单出现，详情见 `evidence/stock307/common-vendor-path-audit.json`。其余路径存在也不代表 ELF 或接口兼容。

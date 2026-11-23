# 小米 17 Ultra / nezha：LineageOS 24 适配草稿 v0.1

这是根据用户提供的 LOS fastboot 包实际解析后编写的第一阶段设备树，**不是作者原始设备树，也不是可以编译完成或刷入的成品**。

## 已确定的输入

- 参考包：`LineageOS-24-Xiaomi17U_nezha-fastboot-20260918.zip`
- Google Drive：<https://drive.google.com/file/d/144t_GDhEDu94Xac4ZDpOTIdc87Qk-aL3/view>
- 包大小：6,296,337,355 字节；目录共 17 项。
- 包内 `android-info.txt`：`require board=nezha`。
- 用户指定原厂底包：`OS3.0.307.0.WPACNXM`。本次尚未下载并比对原厂完整包。
- XDA 链接：<https://xdaforums.com/t/rom-unofficial-nezha-xiaomi-17-ultra-lineageos-24-android-17-2026-09-18.4799476/>。正文访问受限，不能据此断言功能状态或已知问题。
- 公共树：<https://github.com/lolipuru/android_device_xiaomi_sm8850-common>，`lineage-24.0`，提交 `8c56273ba731f8052839be485f6372ae424b0a46`。
- 结构参考：<https://github.com/lolipuru/android_device_xiaomi_pudding>，提交 `bb389f774f611b8234d7592b5ada9f37cccb5dad`。

## 本次完成

- 产品定义、AndroidProducts、设备继承、BoardConfig、独立 fstab 打包配置。
- 基于实际镜像的启动头、DTBO 大小、super 布局、AVB 链描述及模块目录配置。
- 从参考包再现预编译内核输入的脚本；有 SHA-256 校验，禁止混用不同版本镜像。
- vendor 提取入口。**机型专有 blob 清单仍未完成，未伪造一份可用清单。**
- 将证据单独保存为 JSON；没有把第三方二进制驱动或整个 ROM 塞进源码包。

## 已测到的差异

| 项目 | 公共树 / pudding 参考 | 提供的 nezha LOS 包 |
|---|---|---|
| DTBO 镜像大小配置 | 23,068,672 | 镜像大小 33,554,432 字节 |
| super 大小 | 13,421,772,800 | 元数据声明 15,300,820,992 字节 |
| 动态分区组最大值 | 13,417,578,496 | 15,296,626,688 字节 |
| system_dlkm 模块路径 | pudding 使用硬编码内核版本目录 | 此包为 `/lib/modules` 平铺 |
| vbmeta_system 成员 | 含 system_dlkm、pvmfw | product、system、system_ext |
| boot AVB rollback location | 3 | 4；DTBO 使用 3，vendor_boot 使用 5 |
| vendor 安全补丁声明 | 2026-09-01 | 2026-02-01 |

上述镜像大小不能代替实机 GPT 分区容量验证。AVB 描述是参考包的声明，不代表验签成功，也不是要求对原厂设备套用这些值。

内核字符串为 `6.12.23-android16-5-g75e9b1c7ae7c-abogki463945075-4k`；boot 与 vendor_boot 头版本均为 4。boot 头声明 Android 17、2026-09 补丁，而内核分支带 android16，两者不矛盾。不能仅凭字符串证明内核未经修改或与原厂完全一致。

vendor 声明的型号为 `25128PNA1C`、DPI 为 520。其 fingerprint 指向指定 HyperOS 底包，但 vendor 的 release / SDK 声明为 17 / 37，说明不能把这份已改造的 vendor 当作原厂 dump。common 与 pudding 的提取修补也不能不经检查重复应用。

## 尚未解决的专用改动

从参考包 vendor 的 init 和 VINTF 中观察到：

- `nezha_boot_remoteproc` 及与之协调的 CDSP 服务启动。
- `android.hardware.lights-service.nezha`。
- `android.hardware.bluetooth.audio-provider.nezha`。
- nezha 音效 HAL 配置。
- 相机处理属性、ASF 调参文件挂载和对应 watcher。
- 额外的 SELinux 标签修补与开发诊断脚本。

这些只证明包里存在相应配置；没有证明服务都在运行，也没有还原其源码。不要盲目复制调试服务或重复注册 HAL。下一阶段需取得原厂 vendor / odm，区分原厂组件与作者修改，再选择源码重写或合法可复用的组件，逐项整理依赖。

## 使用方式

在 Linux 上使用 Python 3.11+、`e2fsprogs`（debugfs）、系统 `liblz4`。先将参考 fastboot ZIP 解压到本地目录，**不要执行其中的刷机流程**。

```bash
python3 tools/prepare_prebuilts.py /绝对路径/解压后的LOS目录 /绝对路径/新建的nezha-kernel目录
```

该命令只读取镜像并生成本地文件，不访问手机。仅支持本次检查过的包，镜像 SHA-256 不匹配会退出。输出含 kernel、dtb、dtbo、vendor_ramdisk、vendor_dlkm、system_dlkm。匹配的 kernel headers 尚需补齐。

将本仓库克隆到完整 LOS 源码的 `device/xiaomi/nezha`，并将 kernel 目录放到 `device/xiaomi/nezha-kernel` 后，还必须完成以下工作，才能开始有效的整机编译：

1. 补齐 common 的所有配套 hardware / Qualcomm / vendor 依赖。附带的 manifest 只是固定 common 的片段，不是完整构建 manifest。
2. 根据原厂 `OS3.0.307.0.WPACNXM` 完整固件整理公共与机型专有 blobs，完成 `proprietary-files.txt`，审核每条 fixup。
3. 核实 kernel headers、模块加载、ramdisk 生成逻辑和 recovery 打包。
4. 实现或选择上述 nezha 专有硬件服务，核对 common 的指纹、StrongBox、传感器等是否实际匹配。
5. 比对原厂 VINTF、SEPolicy、音频、显示、温控、充电及相机配置，补齐资源覆盖。
6. 编译后检查镜像容量和 AVB 链，再进行实机启动、加密、通信、相机及 SELinux Enforcing 验证。

`extract-files.py` 目前只是接线入口，空的设备清单不能产生完整 vendor。这个包没有编译通过的声明、没有实机通过的声明，也不提供刷机命令。

## 已执行验证

- 用 ZIP 中央目录定位所需条目，取得启动镜像、DLKM、vendor 和 AVB 镜像；已下载条目核对 ZIP CRC。
- 对保存的镜像计算 SHA-256；未下载全部 6.30 GB ZIP，因此没有整包 SHA-256。
- 解析 boot v4、vendor_boot v4、LZ4 ramdisk 和 CPIO；提取 fstab 与模块列表。
- 解码 super_empty 的分区与组元数据；解析 AVB descriptor。
- 将 sparse vendor 转成 raw ext4，读取属性、init 和 VINTF。debugfs 的属主还原提示不影响这些文本内容读取，但不能将该 dump 当作保留完整权限的再打包目录。
- 预编译输入再现脚本在实际已下载镜像上运行验证；未进行 AOSP 全量编译。

原创脚本与草稿配置使用 SPDX Apache-2.0 标记；fstab 保留其原始版权与许可。reference-vendor-build.prop 等文件仅作为来源明确的分析证据，未声称第三方 ROM 的全部内容适用相同许可。

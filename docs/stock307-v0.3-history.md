# Xiaomi 17 Ultra (nezha) — LOS 24 适配 v0.3

第一轮源码适配，基于 OS3.0.307.0.WPACNXM 的 Android 16 原厂文件。未完成 Android 全量编译、C++ 编译或实机验证，不能视为可刷入版本。

## 本轮修改

- 设备树：屏幕密度按原厂设为 480；增加 ST NFC 执行文件标签、指纹设备与触摸节点初始化；建立 2,954 项设备私有文件清单。
- common：独立新增 1,714 项 nezha-stock307 配置，不替换其他设备默认清单；修正 Soter 的 product 路径、WiFiDisplay V1 及其 vendor 模块名称；合并原先会相互覆盖的 blob fixup。
- hardware_xiaomi：通过设备专用 QCOM_ULTRASONIC 开关增加 qcom_us 指纹模块探测，保留 goodix_us2；增加 HAL 空指针及回调注册失败处理。
- common 的 UDFPS 工作线程改为可停止并等待退出，保护扩展指令调用。
- 按 ELF DT_NEEDED 补入 276 项 vendor/odm 依赖。指纹两个库均确认导出 HMI；这不是完整 HAL ABI 兼容性证明。

指纹图标初始几何配置由原厂图标矩形推导，并非测得的物理传感器标定；超声目标矩形另行保留，需验证录入、解锁及 UI 对齐。原厂 NFC 为 ST，清单去掉了公共参考树的 NXP 专用项。参考树中来自其他机型且本固件缺失的三个音频 manifest 未复制，音频 VINTF 仍需构建和实机验证。

## 配套源码

必须配合压缩包中的 common 和 hardware 修改使用。hardware 上游实际基线分支为 lineage-23.2，并没有据此证明与 LOS 24 的所有接口兼容。精确提交见 dependencies-lock.json。common-manifest-fragment.xml 仅提供未打补丁的依赖基线，不能代替完整 LOS 构建 manifest；已有同路径项目时应合并配置，避免重复。

完整包根目录提供三个源码目录和两份上游补丁。设备树目标路径是 device/xiaomi/nezha，公共树是 device/xiaomi/sm8850-common，硬件树是 hardware/xiaomi。可以复制完整源码目录，或者在锁定提交上应用补丁，二选一；不要对已经修改的源码重复打补丁。应用前先执行 git apply --check。后续 repo sync 可能覆盖或拒绝本地修改，应保留自己的提交。

## 提取和检查

以下命令在已准备配套依赖的 LOS 源码根目录执行。需要 Python 3.11+、extract-utils 的依赖与二进制工具。dump 目录包含 vendor、odm、product、system_ext、system；工具同时接受 system 分区内另有 system 子目录的布局。输出 view 必须不存在。

```bash
python3 device/xiaomi/nezha/tools/normalize_dump.py /path/to/stock307-dump /path/to/stock307-view
python3 device/xiaomi/nezha/tools/validate_adaptation.py --dump /path/to/stock307-view --common device/xiaomi/sm8850-common --hardware hardware/xiaomi
PYTHONPATH=tools/extract-utils python3 device/xiaomi/nezha/extract-files.py /path/to/stock307-view
```

最后一步才会复制并修补 blobs，生成 vendor/xiaomi/nezha 和 vendor/xiaomi/sm8850-common。设备脚本会自动选择 nezha-stock307 公共配置。若单独运行 common 的提取脚本，需要设置 XIAOMI_BLOB_PROFILE=nezha-stock307。此包不包含私有二进制和生成的 vendor 仓库。

从已验证的启动分区镜像准备预编译内核输入：

```bash
python3 device/xiaomi/nezha/tools/prepare_prebuilts.py /path/to/stock307-images device/xiaomi/nezha-kernel
```

需要 fsck.erofs、liblz4；输出目录必须不存在。匹配的导出内核头文件仍需提供到 device/xiaomi/nezha-kernel/kernel-headers，不能拿其他设备头文件冒充。

## 已验证与下一步

evidence/stock307-adaptation/validation.json 记录本次检查：4,668 个源路径全部存在；Python/XML 可解析；元数据生成得到设备 938 个、公共 1,177 个模块，没有检测到这两份生成文件中的重复模块名。元数据生成使用未修补原厂文件的链接，因此不证明 blob fixups、全局 Soong 模块依赖、ELF 符号、VINTF 或 SELinux 编译通过。

下一步需要在完整 LOS 24 环境实际运行提取修补，补齐匹配内核头文件和平台依赖，处理完整构建报错，再进行启动及指纹、NFC、相机、音频、网络的实机测试。Android 16→17 的库接口替换沿用了参考树的部分方案，尚未完成逐项符号兼容验证。30 个 framework 或未解析依赖名称保留在 blob-selection.json 供构建阶段审计。

分区大小有些来自镜像或第三方 LOS 元数据，尚未读取实机 GPT。旧 docs 和 proprietary-files.candidates.txt 是历史审计材料，以本 README、当前 proprietary-files.txt 和本轮证据为准。

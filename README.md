# nezha — Evolution X cnb 适配 v0.4

面向用户提供的 evolution-manifest.xml 固定基线。当前为试编译版本，未全量编译、未实机验证。

- 保留 lineage_nezha 产品名称及 vendor/lineage/config/common_full_phone.mk：这是该 Evolution X 版本实际使用的入口。
- 保留 TARGET_NO_KERNEL_OVERRIDE=true 和原厂预编译 kernel、DTB、DTBO、模块配置。
- TARGET_KERNEL_SOURCE 指向独立的 device/xiaomi/nezha-headers；这里是候选已导出 UAPI 头文件及导出包装器，不是完整内核源码。
- common 继续使用 8c56273 基线上的 stock307 专用补丁；hardware/xiaomi 在用户 Evolution X 530376e 基线上只打必要补丁，保留其新增模块。
- 使用用户现有 ff6589c6 版本 extract-utils；两套清单解析兼容性已检查。

安装、提取和编译步骤见适配包根 README.md。baseline-lock.json 记录精确来源。v0.3 的文件清单及证据继续保留；历史 README 不代表当前完成状态。

候选头文件来自 myron，内核二进制和模块仍全部来自 nezha 307。仅证明导出/构建接入方式可行，不能证明 ioctl、结构体布局或厂商驱动 ABI 相同。不要以此重编原厂 .ko。

当前未选用 libudfps_extension.xiaomi；候选显示头文件没有它使用的 FOD_PRESSED_LAYER_ZORDER。没有为了消除潜在报错而猜测添加这个宏。若后续构建选择该模块，应检查真实依赖和驱动接口。

完整 Android 构建、blob fixup 执行、ELF 符号、VINTF、SELinux 和实机功能均仍待验证。原有分区大小、指纹几何及 Android 16→17 ABI 适配限制仍存在。

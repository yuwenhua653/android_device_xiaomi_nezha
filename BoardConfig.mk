# SPDX-License-Identifier: Apache-2.0
DEVICE_PATH := device/xiaomi/nezha
include device/xiaomi/sm8850-common/BoardConfigCommon.mk

TARGET_SCREEN_DENSITY := 480
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/rootdir/etc/fstab.qcom

# Image sizes are observed package sizes, not a readout of the phone's GPT.
BOARD_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_INIT_BOOT_IMAGE_PARTITION_SIZE := 8388608
BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 104857600
BOARD_DTBOIMG_PARTITION_SIZE := 23068672
# Super capacity: reference LOS super_empty metadata, still needs physical verification.
# C2: Group limit remains identical in the stock407 OTA manifest.
BOARD_SUPER_PARTITION_SIZE := 15300820992
BOARD_QTI_DYNAMIC_PARTITIONS_SIZE := 15290335232
AB_OTA_PARTITIONS := $(filter-out pvmfw,$(AB_OTA_PARTITIONS))

# Observed boot v4 / vendor_boot v4 layout.
BOARD_BOOT_HEADER_VERSION := 4
BOARD_INIT_BOOT_HEADER_VERSION := 4
BOARD_KERNEL_PAGESIZE := 4096
BOARD_KERNEL_CMDLINE := video=vfb:640x400,bpp=32,memsize=3072000 erofs.reserved_pages=64 swinfo.fingerprint=nezha:16/OS4.0.7.0.XPACN:user bootconfig
BOARD_BOOTCONFIG := androidboot.hardware=qcom androidboot.hypervisor.protected_vm.supported=true androidboot.hypervisor.version=gunyah androidboot.load_modules_parallel=true androidboot.memcg=1 androidboot.serialconsole=0 androidboot.usbcontroller=a600000.dwc3 androidboot.vendor.qspa=true

ifeq ($(strip $(TARGET_FORCE_PREBUILT_KERNEL)),)
include kernel/xiaomi/nezha/sm8850/android/nezha-native/BoardConfigKernel.mk
include kernel/xiaomi/nezha/sm8850/android/nezha-native/BoardConfigModules.mk

BOARD_KERNEL_SEPARATED_DTBO := true
BOARD_DTBO_CFG := $(DEVICE_PATH)/configs/dtbo.cfg
BOARD_CUSTOM_DTBOIMG_MK := $(DEVICE_PATH)/kernel/dtboimage.mk
BOARD_CUSTOM_DTBIMG_MK := $(DEVICE_PATH)/kernel/dtbimage.mk
else
KERNEL_PATH := $(DEVICE_PATH)-kernel
BOARD_PREBUILT_DTBOIMAGE := $(KERNEL_PATH)/dtbo.img
# Copy the verified concatenated stock407 DTB; *.dtb glob misses dtb.img.
BOARD_PREBUILT_DTBIMAGE_DIR :=
PRODUCT_COPY_FILES += $(KERNEL_PATH)/dtb/dtb.img:dtb.img
TARGET_NO_KERNEL_OVERRIDE := true
# C2/C3: Export matching stock407 UAPI; this directory cannot build a kernel.
TARGET_KERNEL_SOURCE := device/xiaomi/nezha-headers
PRODUCT_COPY_FILES += $(KERNEL_PATH)/kernel:kernel

BOARD_VENDOR_RAMDISK_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load))
BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load.recovery))
BOARD_VENDOR_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_dlkm/modules.load))
# Preserve paths extracted from stock, including its system_dlkm version directory.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_ramdisk/,$(TARGET_COPY_OUT_VENDOR_RAMDISK)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_dlkm/,$(TARGET_COPY_OUT_VENDOR_DLKM)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/system_dlkm/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/lib/modules)
endif

# Stock and reference LOS both put these partitions in vbmeta_system.
BOARD_AVB_VBMETA_SYSTEM := product system system_ext

# Both native DLKM partitions use the stock407 filesystem format.
BOARD_SYSTEM_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
# Stock chain uses boot=3, recovery=1, vbmeta_system=2.
# Rebuild AVB metadata for the custom ROM; do not copy OEM signatures.
BOARD_AVB_BOOT_ROLLBACK_INDEX_LOCATION := 3

# C2: Dates verified from stock407 AVB properties and vendor/build.prop.
BOOT_SECURITY_PATCH := 2026-10-01
VENDOR_SECURITY_PATCH := 2026-10-01
include vendor/xiaomi/nezha/BoardConfigVendor.mk

# Device-specific ST NFC executable label; common only labels the NXP binary.
BOARD_VENDOR_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor

# BEGIN NEZHA MIUICAMERA PORT
include device/xiaomi/nezha-miuicamera/BoardConfig.mk
# END NEZHA MIUICAMERA PORT

# C2: Selected stock407 services provide their own fragments, including ST eSE1.
DEVICE_MANIFEST_CANOE_FILES := $(DEVICE_PATH)/configs/vintf/manifest_canoe.xml
SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS += device/xiaomi/nezha/sepolicy/public
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += device/xiaomi/nezha/sepolicy/private

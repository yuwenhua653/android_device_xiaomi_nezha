# SPDX-License-Identifier: Apache-2.0

DEVICE_PATH := device/xiaomi/nezha

# Properties
TARGET_VENDOR_PROP += $(DEVICE_PATH)/configs/properties/vendor.prop

# Common board configuration
include device/xiaomi/sm8850-common/BoardConfigCommon.mk

# Display
TARGET_SCREEN_DENSITY := 480

# Recovery
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/init/fstab.qcom

# Partitions
BOARD_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_INIT_BOOT_IMAGE_PARTITION_SIZE := 8388608
BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 104857600
BOARD_DTBOIMG_PARTITION_SIZE := 23068672
BOARD_SUPER_PARTITION_SIZE := 15300820992
BOARD_QTI_DYNAMIC_PARTITIONS_SIZE := 15290335232
AB_OTA_PARTITIONS := $(filter-out pvmfw,$(AB_OTA_PARTITIONS))

# Boot images
BOARD_BOOT_HEADER_VERSION := 4
BOARD_INIT_BOOT_HEADER_VERSION := 4
BOARD_KERNEL_PAGESIZE := 4096
BOARD_KERNEL_CMDLINE := video=vfb:640x400,bpp=32,memsize=3072000 erofs.reserved_pages=64 swinfo.fingerprint=nezha:16/OS4.0.7.0.XPACN:user bootconfig
BOARD_BOOTCONFIG := androidboot.hardware=qcom androidboot.hypervisor.protected_vm.supported=true androidboot.hypervisor.version=gunyah androidboot.load_modules_parallel=true androidboot.memcg=1 androidboot.serialconsole=0 androidboot.usbcontroller=a600000.dwc3 androidboot.vendor.qspa=true

# Kernel
ifeq ($(strip $(TARGET_FORCE_PREBUILT_KERNEL)),)
include kernel/xiaomi/sm8850/android/nezha-native/BoardConfigKernel.mk
include kernel/xiaomi/sm8850/android/nezha-native/BoardConfigModules.mk

BOARD_KERNEL_SEPARATED_DTBO := true
BOARD_DTBO_CFG := $(DEVICE_PATH)/configs/dtbo.cfg
BOARD_CUSTOM_DTBOIMG_MK := $(DEVICE_PATH)/kernel/dtboimage.mk
BOARD_CUSTOM_DTBIMG_MK := $(DEVICE_PATH)/kernel/dtbimage.mk
else
KERNEL_PATH := $(DEVICE_PATH)-kernel
BOARD_PREBUILT_DTBOIMAGE := $(KERNEL_PATH)/dtbo.img

# The prebuilt DTB is already concatenated into dtb.img.
BOARD_PREBUILT_DTBIMAGE_DIR :=
PRODUCT_COPY_FILES += $(KERNEL_PATH)/dtb/dtb.img:dtb.img
TARGET_NO_KERNEL_OVERRIDE := true

# Use the matching stock UAPI headers for the prebuilt kernel.
TARGET_KERNEL_SOURCE := device/xiaomi/nezha-headers
PRODUCT_COPY_FILES += $(KERNEL_PATH)/kernel:kernel

BOARD_VENDOR_RAMDISK_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load))
BOARD_VENDOR_RAMDISK_RECOVERY_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_ramdisk/modules.load.recovery))
BOARD_VENDOR_KERNEL_MODULES_LOAD := $(strip $(shell cat $(KERNEL_PATH)/vendor_dlkm/modules.load))

# Keep the versioned system_dlkm directory from the stock image.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_ramdisk/,$(TARGET_COPY_OUT_VENDOR_RAMDISK)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/vendor_dlkm/,$(TARGET_COPY_OUT_VENDOR_DLKM)/lib/modules) \
    $(call find-copy-subdir-files,*,$(KERNEL_PATH)/system_dlkm/,$(TARGET_COPY_OUT_SYSTEM_DLKM)/lib/modules)
endif

# Android Verified Boot
BOARD_AVB_VBMETA_SYSTEM := product system system_ext
BOARD_AVB_BOOT_ROLLBACK_INDEX_LOCATION := 3

# Kernel module partitions
BOARD_SYSTEM_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs

# Security patch levels
BOOT_SECURITY_PATCH := 2026-10-01
VENDOR_SECURITY_PATCH := 2026-10-01

# Proprietary board configuration
include vendor/xiaomi/nezha/BoardConfigVendor.mk

# Vendor SELinux policy
BOARD_VENDOR_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor

# MIUI Camera
include device/xiaomi/nezha-miuicamera/BoardConfig.mk

# VINTF
DEVICE_MANIFEST_CANOE_FILES := $(DEVICE_PATH)/configs/vintf/manifest_canoe.xml

# System extension SELinux policy
SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/public
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/private

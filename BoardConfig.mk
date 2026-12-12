# SPDX-License-Identifier: Apache-2.0

DEVICE_PATH := device/xiaomi/nezha

# Properties
TARGET_VENDOR_PROP += $(DEVICE_PATH)/configs/properties/vendor.prop

# Common board configuration
include device/xiaomi/sm8850-common/BoardConfigCommon.mk

# Display
TARGET_SCREEN_DENSITY := 480

# Partitions
BOARD_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_INIT_BOOT_IMAGE_PARTITION_SIZE := 8388608
BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE := 100663296
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 104857600
BOARD_DTBOIMG_PARTITION_SIZE := 23068672
BOARD_SUPER_PARTITION_SIZE := 15300820992
BOARD_QTI_DYNAMIC_PARTITIONS_SIZE := 15290335232
AB_OTA_PARTITIONS := $(filter-out pvmfw,$(AB_OTA_PARTITIONS))

# Kernel
include $(COMMON_PATH)/kernel/nezha/BoardConfigKernel.mk

# Android Verified Boot
BOARD_AVB_VBMETA_SYSTEM := product system system_ext
BOARD_AVB_BOOT_ROLLBACK_INDEX_LOCATION := 3

# Kernel module partitions
BOARD_SYSTEM_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs

# Device-specific sysfs labels
BOARD_ODM_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/odm

# Security patch levels
BOOT_SECURITY_PATCH := 2026-10-01
VENDOR_SECURITY_PATCH := 2026-10-01

# Proprietary board configuration
include vendor/xiaomi/nezha/BoardConfigVendor.mk

# MIUI Camera
include device/xiaomi/nezha-miuicamera/BoardConfig.mk

# VINTF
DEVICE_MANIFEST_CANOE_FILES := $(DEVICE_PATH)/configs/vintf/manifest_canoe.xml

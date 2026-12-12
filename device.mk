# SPDX-License-Identifier: Apache-2.0

LOCAL_PATH := device/xiaomi/nezha

# Common device configuration
$(call inherit-product, device/xiaomi/sm8850-common/common.mk)

# Proprietary files
$(call inherit-product, vendor/xiaomi/nezha/nezha-vendor.mk)

# Kernel
ifeq ($(strip $(TARGET_FORCE_PREBUILT_KERNEL)),)
$(call inherit-product, kernel/xiaomi/sm8850/android/nezha-native/device.mk)
endif

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += $(LOCAL_PATH)

# Wireless display
PRODUCT_PACKAGES += \
    libnezha_wfd_input_shim \
    libgui_shim

# Use the device fstab in vendor and the first-stage ramdisk.
PRODUCT_PACKAGES := $(filter-out fstab.qcom,$(PRODUCT_PACKAGES))
PRODUCT_PACKAGES += fstab.nezha

PRODUCT_COPY_FILES := $(filter-out %:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom,$(PRODUCT_COPY_FILES))
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/init/fstab.qcom:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom

# Partitions
PRODUCT_BUILD_PVMFW_IMAGE := false

# Fingerprint
$(call soong_config_set,XIAOMI_BIOMETRICS_FINGERPRINT,QCOM_ULTRASONIC,true)

# Init
PRODUCT_PACKAGES += init.nezha.rc

# Runtime dependencies of proprietary audio and camera libraries
PRODUCT_PACKAGES += \
    libmemunreachable.vendor \
    vendor.qti.hardware.camera.offlinecamera-V2-ndk.vendor

# Build these resources into the target APKs ahead of the common overlays.
DEVICE_PACKAGE_OVERLAYS := $(LOCAL_PATH)/overlay $(DEVICE_PACKAGE_OVERLAYS)
PRODUCT_ENFORCE_RRO_EXCLUDED_OVERLAYS += $(LOCAL_PATH)/overlay

# MIUI Camera
$(call inherit-product, device/xiaomi/nezha-miuicamera/device.mk)

PRODUCT_PRODUCT_PROPERTIES += \
    ro.product.camera.livephoto.support?=3

# Display
PRODUCT_PACKAGES += \
    vendor.qti.hardware.display.composer3-V4-ndk.vendor

# Runtime overlays
PRODUCT_PACKAGES += \
    NezhaUdfpsVisualOverlay

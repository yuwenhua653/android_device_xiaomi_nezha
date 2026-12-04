# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := device/xiaomi/nezha
$(call inherit-product, device/xiaomi/sm8850-common/common.mk)
LOCAL_PATH := device/xiaomi/nezha

# C2: Extract the device blobs from the exact stock407 package.
$(call inherit-product, vendor/xiaomi/nezha/nezha-vendor.mk)

ifeq ($(strip $(TARGET_FORCE_PREBUILT_KERNEL)),)
$(call inherit-product, kernel/xiaomi/nezha/sm8850/android/nezha-native/device.mk)
endif
PRODUCT_SOONG_NAMESPACES += $(LOCAL_PATH)

# Bridge the stock307 WFD framework interfaces.
PRODUCT_PACKAGES += libnezha_wfd_input_shim libgui_shim

# Use the observed nezha fstab at both boot stages; remove common's duplicate.
PRODUCT_PACKAGES := $(filter-out fstab.qcom,$(PRODUCT_PACKAGES))
PRODUCT_PACKAGES += fstab.nezha
PRODUCT_COPY_FILES := $(filter-out %:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom,$(PRODUCT_COPY_FILES))
PRODUCT_COPY_FILES += $(LOCAL_PATH)/rootdir/etc/fstab.qcom:$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk/fstab.qcom

# No pvmfw image is shipped in this reference fastboot package.
# This does not imply that the physical device lacks that partition.
PRODUCT_BUILD_PVMFW_IMAGE := false

# Enable the additional legacy module only for this device.
$(call soong_config_set,XIAOMI_BIOMETRICS_FINGERPRINT,QCOM_ULTRASONIC,true)
TARGET_VENDOR_PROP += device/xiaomi/nezha/configs/vendor.prop
PRODUCT_PACKAGES += init.nezha.rc

# BEGIN NEZHA MEMUNREACHABLE RUNTIME
# Stock audio/camera DISABLE_DEPS prebuilts need explicit runtime installation.
PRODUCT_PACKAGES += libmemunreachable.vendor
# END NEZHA MEMUNREACHABLE RUNTIME

# BEGIN NEZHA OFFLINECAMERA RUNTIME
# DISABLE_DEPS camera blobs require an explicit source vendor runtime.
PRODUCT_PACKAGES += vendor.qti.hardware.camera.offlinecamera-V2-ndk.vendor
# END NEZHA OFFLINECAMERA RUNTIME

# BEGIN NEZHA VERIFIED DISPLAY GEOMETRY
# Compile these device-specific resources into their target APKs.
# Put this directory first: the build gives earlier device overlays priority.
DEVICE_PACKAGE_OVERLAYS := device/xiaomi/nezha/overlay-geometry $(DEVICE_PACKAGE_OVERLAYS)
PRODUCT_ENFORCE_RRO_EXCLUDED_OVERLAYS += device/xiaomi/nezha/overlay-geometry
# END NEZHA VERIFIED DISPLAY GEOMETRY

# BEGIN NEZHA APERTURE JPEG_R COMPATIBILITY
# Compile the device-specific Aperture capability filter into its APK.
DEVICE_PACKAGE_OVERLAYS := device/xiaomi/nezha/overlay-camera-compat $(DEVICE_PACKAGE_OVERLAYS)
PRODUCT_ENFORCE_RRO_EXCLUDED_OVERLAYS += device/xiaomi/nezha/overlay-camera-compat
# END NEZHA APERTURE JPEG_R COMPATIBILITY

# BEGIN NEZHA MIUICAMERA PORT
$(call inherit-product, device/xiaomi/nezha-miuicamera/device.mk)
# END NEZHA MIUICAMERA PORT

# C2: QFD libraries and configuration now come from the stock407 device list.

# BEGIN NEZHA CAMERA R2 LIVEPHOTO PRODUCT PROPERTY
# Product init owns this stock MiuiCamera feature property.
PRODUCT_PRODUCT_PROPERTIES += ro.product.camera.livephoto.support?=3
# END NEZHA CAMERA R2 LIVEPHOTO PRODUCT PROPERTY

# Required by the stock407 display composer service.
PRODUCT_PACKAGES += vendor.qti.hardware.display.composer3-V4-ndk.vendor
PRODUCT_PACKAGES += NezhaUdfpsVisualOverlay

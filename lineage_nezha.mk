# SPDX-License-Identifier: Apache-2.0
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)
$(call inherit-product, device/xiaomi/nezha/device.mk)

PRODUCT_NAME := lineage_nezha
PRODUCT_DEVICE := nezha
PRODUCT_BRAND := Xiaomi
PRODUCT_MANUFACTURER := xiaomi
# Generic display name: stock ODM and reference LOS report different SKU identifiers.
PRODUCT_MODEL := Xiaomi 17 Ultra
PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

# BEGIN NEZHA LOCAL ADB DEBUG
$(call inherit-product-if-exists, device/xiaomi/nezha/debug-adb-local/product.mk)
# END NEZHA LOCAL ADB DEBUG

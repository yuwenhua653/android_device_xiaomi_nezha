# SPDX-License-Identifier: Apache-2.0

# Base product
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# Evolution X
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

# Device
$(call inherit-product, device/xiaomi/nezha/device.mk)

# Device identifiers
PRODUCT_NAME := lineage_nezha
PRODUCT_DEVICE := nezha
PRODUCT_BRAND := Xiaomi
PRODUCT_MANUFACTURER := xiaomi
PRODUCT_MODEL := Xiaomi 17 Ultra

PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

# Optional local debugging configuration
$(call inherit-product-if-exists, device/xiaomi/nezha/debug-adb-local/product.mk)

# Local debugging only. Do not publish a ROM containing your host's ADB key.
ifneq ($(filter eng userdebug,$(TARGET_BUILD_VARIANT)),)
PRODUCT_ADB_KEYS := device/xiaomi/nezha/debug-adb-local/adbkey.pub
PRODUCT_PACKAGES_DEBUG += adb_keys
endif

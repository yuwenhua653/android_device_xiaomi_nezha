# Device Tree for Xiaomi 17 Ultra (nezha)

## Spec Sheet

| Feature | Specification |
| :--- | :--- |
| CPU | 2 × Oryon Prime up to 4.6 GHz + 6 × Oryon Performance up to 3.62 GHz |
| Chipset | Qualcomm Snapdragon 8 Elite Gen 5 (SM8850, 3 nm) |
| GPU | Adreno 840 |
| Memory | 12 GB / 16 GB LPDDR5X |
| Shipped Software | Android 16, Xiaomi HyperOS 3 |
| Storage | 512 GB / 1 TB UFS 4.1 |
| Battery | 6,800 mAh (China), 90 W wired and 50 W wireless charging |
| Dimensions | 162.9 × 77.6 × 8.29 mm |
| Display | 6.9-inch HyperRGB OLED, 2608 × 1200, 1–120 Hz |
| Rear Camera | 50 MP main, 23 mm, f/1.67, 1-inch sensor, OIS |
| | 200 MP telephoto, 75–100 mm, f/2.39–2.96, optical zoom, OIS |
| | 50 MP ultrawide, 14 mm, f/2.2, 115° field of view |
| Front Camera | 50 MP, 21 mm, f/2.2, autofocus |
| Release Date | December 2025 (China) |

[Full specifications](https://www.mi.com/prod/xiaomi-17-ultra/specs) · [SM8850 common tree and build instructions](https://github.com/yuwenhua653/android_device_xiaomi_sm8850-common/tree/lineage-24.0#xiaomi-17-ultra-nezha)

## Device Picture

[![Xiaomi 17 Ultra](https://i02.appmifile.com/809_operator_sg/07/02/2026/befa336850fc137b9a0bb3fabcfca3f5.png)](https://www.mi.com/prod/xiaomi-17-ultra)

## Nezha 407 UWB and thermal inputs

Refresh the proprietary files with `extract-files.py` using a complete
`OS4.0.7.0.XPACNXM` dump. Include both `odm` and `vendor` from the same
build. The extractor checks both UWB inputs and gives the matching
libbase provider a private name in ODM. From the Android source root,
refresh only the device vendor tree with the command below. Replace
`/path/to/407` with the directory containing both partitions.

```sh
(cd device/xiaomi/nezha && ./extract-files.py --only-target /path/to/407)
```

The [thermal HAL patch](patches/thermal/nezha-calibrated-skin.patch) uses
the calibrated `mi-board-skin` sensor on Nezha. Apply it once to the
separate thermal project from the Android source root before building
the vendor image. Skip it if the HAL already includes this change.

```sh
patch_file="$PWD/device/xiaomi/nezha/patches/thermal/nezha-calibrated-skin.patch"
git -C hardware/qcom-caf/thermal apply --check "$patch_file" &&
    git -C hardware/qcom-caf/thermal apply "$patch_file"
```

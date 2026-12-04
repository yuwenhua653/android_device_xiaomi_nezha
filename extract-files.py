#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import os
os.environ["XIAOMI_BLOB_PROFILE"] = "nezha-stock407"

import extract_utils.tools
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/xiaomi/sm8850-common',
    'hardware/qcom-caf/sm8850',
    'hardware/qcom-caf/wlan',
    'hardware/xiaomi',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/xiaomi/sm8850-common',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
}

blob_fixups: blob_fixups_user_type = {
    # NEZHA_STOCK407_PENDANT_SYMBOL_VERSION
    'odm/lib64/libpendant_wrapper.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    # BEGIN NEZHA PRIMARY AUDIO AIDL COMPAT FIX
    'odm/etc/audio/audio_module_config_primary.xml': blob_fixup()
        .regex_replace('(?ms)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n        <mixPort name="virtual_deep_buffer"[^>]*>\\n.*?        </mixPort>\\n        <!-- END Audio_MultiRoute -->\\n', '')
        .regex_replace('(?ms)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n        <devicePort tagName="Multiroute"[^>]*>\\n.*?        </devicePort>\\n        <!-- END Audio_MultiRoute -->\\n', '')
        .regex_replace('(?m)^        <route type="mix" sink="Multiroute"  sources="virtual_deep_buffer"/>\\n', '')
        .regex_replace(',virtual_deep_buffer(?=")', '')
        .regex_replace(' audio/vnd\\.mi\\.mihc(?=")', '')
        .regex_replace('(?m)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n', '')
        .regex_replace('(?m)^        <!-- END Audio_MultiRoute -->\\n', ''),
    # END NEZHA PRIMARY AUDIO AIDL COMPAT FIX
    # BEGIN NEZHA AUDIO POLICY INCLUDE FIX
    'odm/etc/audio/sku_canoe_qssi/audio_policy_configuration.xml': blob_fixup()
        .regex_replace('(?m)^        <!-- Bluetooth Audio HAL for hearing aid -->\\n        <xi:include href="/vendor/etc/bluetooth_qti_hearing_aid_audio_policy_configuration\\.xml"/>\\n\\n', ''),
    # END NEZHA AUDIO POLICY INCLUDE FIX
    'odm/lib64/libmiportrait_beauty_release.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_unlock'),
    'odm/lib64/libdynamicelvss.so': blob_fixup()
        .replace_needed(
            'android.hardware.sensors-V2-ndk.so',
            'android.hardware.sensors-V3-ndk.so',
        ),
    (
        'odm/etc/camera/snsc_bokeh_motiontuning.xml',
        'odm/etc/camera/snsc_enhance_motiontuning.xml',
        'odm/etc/camera/snsc_noface_motiontuning.xml',
        'odm/etc/camera/snsc_motiontuning.xml'
    ): blob_fixup()
        .regex_replace('xml=version', 'xml version'),
    (
        'vendor/lib64/libcameraopt.so',
    ): blob_fixup()
        .add_needed('libprocessgroup_shim.so'),
    (
        'odm/lib64/libMiEmojiEffect.so',
        'odm/lib64/libMiVideoFilter.so',
        'odm/lib64/libAncHumanPreviewBokeh.so',
        'odm/lib64/libarcsoft_beautyshot.so',
        'odm/lib64/libwa_widelens_undistort.so',
        'odm/lib64/libMiPhotoFilter.so'
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lockPlanes')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_isSupported'),
    (
        'odm/lib64/camera/components/com.qti.node.dewarp.so',
        'odm/lib64/vendor.qti.hardware.camera.offlinecamera-service-impl.so',
    ): blob_fixup()
        .remove_needed('android.hardware.graphics.allocator-V1-ndk.so'),
    (
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-V1-ndk.so',
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-client.so',
       'vendor/lib64/vendor.xiaomi.hardware.camera.injection-service.so',
    ): blob_fixup()
        .replace_needed(
            'android.hardware.camera.device-V1-ndk.so',
            'android.hardware.camera.device-V2-ndk.so'
        ),
    (
        'odm/lib64/camera/plugins/com.xiaomi.plugin.losslessjpeg.so'
    ): blob_fixup()
        .replace_needed(
            'libdng_sdk.so',
            'libdng_sdk-nezha.so'
        ),
    (
        "odm/lib64/camera/dynamicplugins/com.xiaomi.plugin.mialgoallinone.so",
        "odm/lib64/camera/plugins/com.xiaomi.plugin.anchor.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.asd.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamb2y.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamformatconvertor.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamheic.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamjpeg.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcammfnr.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcammlawb.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuveis.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuvreprocess.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuvsplit.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineawbideal.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineb2y.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineehdr.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineformatconvertor.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinehdrraw2y.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineheic.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinei2y.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinejpeg.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinemfnr.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinemlawb.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinetintless.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinetintlesshdr.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuveis.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvreprocess.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvsplit.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvwarp.so",
        "odm/lib64/com.xiaomi.plugin.ecdengine.so",
        "odm/bin/hw/vendor.qti.camera.provider-service_64",
        "odm/lib64/camera/components/com.mi.node.fd.so",
        "odm/lib64/camera/components/com.qti.node.fd.so",
        "odm/lib64/com.xiaomi.stubv1.camx.so",
        "odm/lib64/hw/camera.qcom.core.so",
        "odm/lib64/libcamxdumpinforecorder.so",
        "odm/lib64/libmicamera_hal_core.so",
        "odm/lib64/libsimulation.so",
        "odm/lib64/com.xiaomi.stub.chi.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamawbideal.so",
        "odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamtintless.so",
        "odm/lib64/libmicamera_aidl_provider.so",
    ): blob_fixup()
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v36.so'
        ),
}  # fmt: skip


# C2: Extract-utils applies fixups to installed destinations, after renames.
from pathlib import Path
_selected = {
    line.split('|')[0].split(';')[0].lstrip('-').split(':')[-1]
    for line in Path(__file__).with_name('proprietary-files.txt').read_text().splitlines()
    if line and not line.startswith('#')
}
_filtered = {}
for _paths, _fixup in blob_fixups.items():
    for _path in ((_paths,) if isinstance(_paths, str) else _paths):
        if _path in _selected:
            _filtered[_path] = _fixup
blob_fixups = _filtered

# BEGIN NEZHA CAMERA MCX R2 FIXUP
from importlib.util import spec_from_file_location as _nezha_mcx_spec_from_path
from importlib.util import module_from_spec as _nezha_mcx_module_from_spec
from pathlib import Path as _nezha_mcx_Path

_nezha_mcx_spec = _nezha_mcx_spec_from_path(
    'nezha_camera_mcx_fixup',
    _nezha_mcx_Path(__file__).with_name('nezha_camera_mcx_fixup.py'))
_nezha_mcx_helper = _nezha_mcx_module_from_spec(_nezha_mcx_spec)
_nezha_mcx_spec.loader.exec_module(_nezha_mcx_helper)

_nezha_mcx_path = 'odm/lib64/hw/com.qti.chi.override.so'
if _nezha_mcx_path not in _selected:
    raise RuntimeError('MCX R2: odm CHI missing from proprietary-files.txt')
if any(_nezha_mcx_path in ((key,) if isinstance(key, str) else key)
       for key in blob_fixups):
    raise RuntimeError('MCX R2: odm CHI already has another fixup')
blob_fixups[_nezha_mcx_path] = blob_fixup().call(
    _nezha_mcx_helper.mcx_fixup, need_tmp_dir=False)
del _nezha_mcx_path
del _nezha_mcx_spec, _nezha_mcx_helper, _nezha_mcx_Path
del _nezha_mcx_spec_from_path, _nezha_mcx_module_from_spec
# END NEZHA CAMERA MCX R2 FIXUP

module = ExtractUtilsModule(
    'nezha',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    check_elf=True,
    # Firmware partitions are prepared separately from verified stock images.
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8850-common', module.vendor
    )
    utils.run()

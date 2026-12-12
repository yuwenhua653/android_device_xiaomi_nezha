#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path

# Select the matching common blob list before loading extract-utils.
os.environ['XIAOMI_BLOB_PROFILE'] = 'nezha-stock407'

import extract_utils.tools
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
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
    'vendor/xiaomi/sm8850-common/profiles/nezha',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
}

blob_fixups: blob_fixups_user_type = {
    # Graphics
    'odm/lib64/libpendant_wrapper.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    # Audio
    'odm/etc/audio/audio_module_config_primary.xml': blob_fixup()
        .regex_replace('(?ms)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n        <mixPort name="virtual_deep_buffer"[^>]*>\\n.*?        </mixPort>\\n        <!-- END Audio_MultiRoute -->\\n', '')
        .regex_replace('(?ms)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n        <devicePort tagName="Multiroute"[^>]*>\\n.*?        </devicePort>\\n        <!-- END Audio_MultiRoute -->\\n', '')
        .regex_replace('(?m)^        <route type="mix" sink="Multiroute"  sources="virtual_deep_buffer"/>\\n', '')
        .regex_replace(',virtual_deep_buffer(?=")', '')
        .regex_replace(' audio/vnd\\.mi\\.mihc(?=")', '')
        .regex_replace('(?m)^        <!-- MIUI ADD: Audio_MultiRoute -->\\n', '')
        .regex_replace('(?m)^        <!-- END Audio_MultiRoute -->\\n', ''),
    'odm/etc/audio/sku_canoe_qssi/audio_policy_configuration.xml': blob_fixup()
        .regex_replace('(?m)^        <!-- Bluetooth Audio HAL for hearing aid -->\\n        <xi:include href="/vendor/etc/bluetooth_qti_hearing_aid_audio_policy_configuration\\.xml"/>\\n\\n', ''),

    # Camera and display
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
    'vendor/lib64/libcameraopt.so': blob_fixup()
        .add_needed('libprocessgroup_shim.so'),
    (
        'odm/lib64/libMiEmojiEffect.so',
        'odm/lib64/libMiVideoFilter.so',
        'odm/lib64/libAncHumanPreviewBokeh.so',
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
    'odm/lib64/camera/plugins/com.xiaomi.plugin.losslessjpeg.so': blob_fixup()
        .replace_needed(
            'libdng_sdk.so',
            'libdng_sdk-nezha.so'
        ),
    (
        'odm/lib64/camera/dynamicplugins/com.xiaomi.plugin.mialgoallinone.so',
        'odm/lib64/camera/plugins/com.xiaomi.plugin.anchor.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.asd.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamb2y.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamformatconvertor.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamheic.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamjpeg.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcammfnr.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcammlawb.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuveis.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuvreprocess.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamyuvsplit.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineawbideal.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineb2y.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineehdr.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineformatconvertor.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinehdrraw2y.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineheic.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinei2y.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinejpeg.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinemfnr.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinemlawb.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinetintless.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlinetintlesshdr.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuveis.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvreprocess.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvsplit.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offlineyuvwarp.so',
        'odm/lib64/com.xiaomi.plugin.ecdengine.so',
        'odm/bin/hw/vendor.qti.camera.provider-service_64',
        'odm/lib64/camera/components/com.mi.node.fd.so',
        'odm/lib64/camera/components/com.qti.node.fd.so',
        'odm/lib64/com.xiaomi.stubv1.camx.so',
        'odm/lib64/hw/camera.qcom.core.so',
        'odm/lib64/libcamxdumpinforecorder.so',
        'odm/lib64/libmicamera_hal_core.so',
        'odm/lib64/libsimulation.so',
        'odm/lib64/com.xiaomi.stub.chi.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamawbideal.so',
        'odm/lib64/camera/preloadplugins/com.xiaomi.plugin.offcamtintless.so',
        'odm/lib64/libmicamera_aidl_provider.so',
    ): blob_fixup()
        .replace_needed(
            'libtinyxml2.so',
            'libtinyxml2-v36.so'
        ),
}  # fmt: skip


def load_camera_fixup():
    # The working directory can differ when extract-utils imports this file.
    spec = spec_from_file_location(
        'nezha_camera_mcx_fixup',
        Path(__file__).with_name('nezha_camera_mcx_fixup.py'),
    )
    helper = module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper.mcx_fixup


def load_uwb_fixup():
    spec = spec_from_file_location(
        'nezha_uwb_407',
        Path(__file__).with_name('nezha_uwb_407.py'),
    )
    helper = module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper.fix_extracted


def device_blob_fixups(fixups):
    # Fixups are keyed by the destination path after any blob renames.
    destinations = {
        line.split('|')[0].split(';')[0].lstrip('-').split(':')[-1]
        for line in Path(__file__).with_name('proprietary-files.txt').read_text().splitlines()
        if line and not line.startswith('#')
    }
    selected = {
        path: fixup
        for paths, fixup in fixups.items()
        for path in ((paths,) if isinstance(paths, str) else paths)
        if path in destinations
    }

    chi = 'odm/lib64/hw/com.qti.chi.override.so'
    if chi not in destinations:
        raise RuntimeError('MCX R2: odm CHI missing from proprietary-files.txt')
    if chi in selected:
        raise RuntimeError('MCX R2: odm CHI already has another fixup')
    selected[chi] = blob_fixup().call(load_camera_fixup(), need_tmp_dir=False)
    # The 407 service needs the matching libbase fmt ABI. Keep it private
    # to UWB, leaving the shared vendor libbase and camera fixups intact.
    uwb_paths = ('odm/lib64/android.hardware.uwb@impl-qti.so', 'odm/lib64/libuwbb.so')
    uwb_fixup = load_uwb_fixup()
    for path in uwb_paths:
        if path not in destinations or path in selected:
            raise RuntimeError(f'Unexpected 407 UWB fixup destination: {path}')
        selected[path] = blob_fixup().call(uwb_fixup, need_tmp_dir=False)
    return selected


blob_fixups = device_blob_fixups(blob_fixups)

module = ExtractUtilsModule(
    'nezha',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    check_elf=True,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8850-common', module.vendor
    )
    utils.run()

#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-FileCopyrightText: 2026 btwmarcel
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_lib import (
    lib_fixups,
)

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)

from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/xiaomi/zircon',
    'hardware/mediatek',
    'hardware/xiaomi'
]

blob_fixups: blob_fixups_user_type = {
    'vendor/lib64/hw/hwcomposer.mtk_common.so': blob_fixup()
        .binary_regex_replace(
            b'/sys/class/mi_display/disp-DSI-0/brightness_clone\x00',
            b'/sys/class/leds/lcd-backlight/brightness'.ljust(50, b'\x00'),
        )
        .sig_replace(
            '5f 07 00 71 a0 00 00 54 e0 03 13 aa e1 03 1f 2a 4f 21 02 94 a0 00 00 36 68 32 80 52',
            '5f 07 00 71 a0 00 00 54 68 52 40 b9 08 75 1b 53 1f 0d 00 71 a1 00 00 54 68 32 80 52',
        ),
    ('vendor/bin/hw/android.hardware.media.c2@1.2-mediatek-64b',): blob_fixup()
        .add_needed('libstagefright_foundation-v33.so'),

    ('vendor/lib64/libcodec2_mtk_vdec.so', 'vendor/lib64/libcodec2_mtk_venc.so'): blob_fixup()
        .replace_needed('libformatter.so', 'libformatter-mtk.so'),

    ('vendor/lib64/hw/sensors.mediatek.V2.0.so', 'vendor/lib64/libcodec2_mtk_c2store.so', 'vendor/lib64/libcodec2_mtk_vdec.so',
        'vendor/lib64/libcodec2_mtk_venc.so', 'vendor/lib64/libcodec2_vpp_AIMEMC_plugin.so', 'vendor/lib64/libcodec2_vpp_AISR_plugin.so',
        'vendor/lib64/libcodec2_vpp_dolby_plugin.so', 'vendor/lib64/libcodec2_vpp_gc_plugin.so', 'vendor/lib64/libcodec2_vpp_mi_plugin.so',
        'vendor/lib64/libcodec2_vpp_qt_plugin.so', 'vendor/lib64/libcodec2_vpp_rs_plugin.so'): blob_fixup()
        .replace_needed('libstagefright_foundation.so', 'libstagefright_foundation-v33.so'),

    'odm/lib64/libmt_mitee@1.3.so': blob_fixup()
        .replace_needed('android.hardware.security.keymint-V2-ndk.so',
                        'android.hardware.security.keymint-V4-ndk.so')
        .replace_needed('libkeymint_support.so',
                    'libkeymint_support_V4.so'),

    (
        'vendor/lib/vendor.mediatek.hardware.pq_aidl-V1-ndk.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V1-ndk.so',
        'vendor/lib/vendor.mediatek.hardware.pq_aidl-V2-ndk.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V2-ndk.so',
        'vendor/lib/vendor.mediatek.hardware.pq_aidl-V3-ndk.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V3-ndk.so',

    ): blob_fixup()
        .replace_needed('android.hardware.graphics.common-V3-ndk.so',
                        'android.hardware.graphics.common-V7-ndk.so'),

    (
        'vendor/lib64/libcodec2_vpp_AIMEMC_plugin.so',
        'vendor/lib64/libcodec2_vpp_AISR_plugin.so',
    ): blob_fixup()
        .replace_needed('android.hardware.graphics.allocator-V1-ndk.so',
                        'android.hardware.graphics.allocator-V2-ndk.so')
        .replace_needed('android.hardware.graphics.common-V3-ndk.so',
                        'android.hardware.graphics.common-V7-ndk.so'),

    (
        'system_ext/lib/vendor.mediatek.hardware.camera.isphal-V1-ndk.so',
        'system_ext/lib64/vendor.mediatek.hardware.camera.isphal-V1-ndk.so',
    ): blob_fixup()
        .replace_needed('android.hardware.graphics.common-V6-ndk.so',
                        'android.hardware.graphics.common-V7-ndk.so'),

    'vendor/bin/hw/android.hardware.graphics.composer@3.1-service': blob_fixup()
        .replace_needed('android.hardware.graphics.composer@2.1-resources.so',
                        'android.hardware.graphics.composer@2.1-resources-v34.so'),

    (
        'odm/lib/hw/displayfeature.default.so',
        'odm/lib64/hw/displayfeature.default.so',
        'vendor/bin/dconfig',
        'vendor/lib/hw/vendor.mediatek.hardware.pq_aidl-impl.so',
        'vendor/lib64/hw/vendor.mediatek.hardware.pq_aidl-impl.so',
        'vendor/lib/libmmlpqImpl.so',
        'vendor/lib64/libmmlpqImpl.so',
        'vendor/lib/libpqxmlparser.so',
        'vendor/lib64/libpqxmlparser.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    'vendor/lib64/libcom.xiaomi.grallocutils.so': blob_fixup()
        .add_needed('libui_shim.so'),

    ('vendor/lib64/libalAILDC.so', 'vendor/lib64/libalLDC.so', 'vendor/lib64/libalhLDC.so'): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    'vendor/lib64/libneuralnetworks_sl_driver_mtk_prebuilt.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_createFromHandle')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_getNativeHandle')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    'vendor/lib64/libMiPhotoFilter.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_isSupported')
        .clear_symbol_version('AHardwareBuffer_lockPlanes')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),

    (
        'vendor/lib64/libmialgoengine.so',
        'vendor/lib64/libcam.hal3a.so',
        'vendor/lib64/libcam.hal3a.ctrl.so',
        'vendor/lib64/hw/hwcomposer.mtk_common.so',
        'vendor/lib64/libmtkcam_cputrack.so',
        'vendor/lib64/libmtkcam_request_requlator.so'
    ): blob_fixup()
        .add_needed('libprocessgroup_shim.so'),

    (
        'vendor/lib64/libnvram.so',
        'vendor/bin/hw/android.hardware.usb-aidl-service.mediatekv1.0',
        'odm/lib64/tms-utils.so',
        'odm/lib64/nfc_nci.thn31nfc.tms.so',
        'odm/lib64/nfc_nci.nqx.default.hw.so'
    ): blob_fixup()
        .add_needed('libbase_shim.so'),

    'vendor/bin/mnld': blob_fixup()
        .replace_needed('libmnl.so', 'libmnl-mtk.so'),

    'odm/lib64/hw/vendor.xiaomi.sensor.citsensorservice@2.0-impl.so': blob_fixup()
        .add_needed('libui_shim.so')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    ('vendor/lib/hw/audio.primary.mediatek.so',
     'vendor/lib64/hw/audio.primary.mediatek.so'): blob_fixup()
        .replace_needed('libalsautils.so', 'libalsautils-v33.so')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    'vendor/bin/hw/mtkfusionrild': blob_fixup()
        .add_needed('libutils-v33.so'),

    'system_ext/lib64/libimsma.so': blob_fixup()
        .replace_needed('libsink.so', 'libsink-mtk.so'),

    'system_ext/lib64/libsink-mtk.so': blob_fixup()
        .add_needed('libaudioclient_shim.so'),

    (
        'system_ext/lib64/libdolbyacse_jni.so',
        'system_ext/lib64/libmtk_vt_service.so',
        'system_ext/lib64/libmtk_vt_wrapper.so',
    ): blob_fixup()
        .replace_needed('libnativehelper.so', 'libnativehelper_shim.so'),

    'system_ext/priv-app/ImsService/ImsService.apk': blob_fixup()
        .apktool_patch('blob-patches/ImsService/'),

    'vendor/bin/hw/mt6886/camerahalserver': blob_fixup()
        .add_needed('libshim_cam_y16.so'),

    'vendor/lib64/libmtkcam_hal_core_utils.so': blob_fixup()
        .sig_replace(
            'fd 7b c6 a8 c0 03 5f d6 00 02 80 52 5b 23 00 94',
            'fd 7b c6 a8 c0 03 5f d6 95 ff ff 17 5b 23 00 94',
        )
        .sig_replace(
            'e0 03 15 aa 51 23 00 94 00 02 80 52 4b 23 00 94',
            'e0 03 15 aa 51 23 00 94 85 ff ff 17 4b 23 00 94',
        ),

    'vendor/lib64/libaicapturecore.so': blob_fixup()
        .binary_regex_replace(
            b'\xc0\xfd\x07\x36\xe8\x17\x40\xb9\x1f\x05\x00\x71\x61\xfd\xff\x54\x68\x8e\x41\xb9\x88\x07\xf8\x36',
            b'\x80\x00\x00\x36\xe8\x17\x40\xb9\x1f\x05\x00\x71\x21\x00\x00\x54\x68\x8e\x41\xb9\x28\xfd\xff\x36',
        ),

    'vendor/lib64/libmtkcam_hal_core_featurepolicy.so': blob_fixup()
        .sig_replace(
            '00 05 00 54 e0 83 03 91 e1 03 1f 2a 02 80 80 52 b8 44 01 94 e8 43 40 f9 09 fc ff f0 4a fc ff b0 29 4d 0f 91 4a 45 39 91 e3 fb ff d0 08 01 40 39 e4 fb ff f0 06 fc ff b0 e7 df 40 b9 63 ec 33 91',
            '28 00 00 14 f4 bb 40 b9 9f 06 00 71 a0 1d 00 54 08 03 40 f9 a1 00 80 52 e2 e3 02 91 21 00 a0 72 23 00 80 52 ff bb 00 b9 00 21 00 91 f1 45 01 94 e8 bb 40 b9 1f f1 00 71 f4 17 9f 1a e1 00 00 14',
        )
        .sig_replace(
            'ff bb 00 b9 00 21 00 91 0e 45 01 94 f4 bb 40 b9 c8 03 80 52',
            'ff bb 00 b9 00 21 00 91 0e 45 01 94 12 ff ff 17 c8 03 80 52',
        )
        .sig_replace(
            'e8 97 41 b9 1f 05 00 71 a1 09 00 54',
            'e8 97 41 b9 1f 05 00 71 21 06 00 54',
        )
        .sig_replace(
            '1f 01 09 6a a0 03 00 54 e0 83 14 91 e1 03 1f 2a 02 80 80 52 10 8d 00 94',
            '1e 00 00 14 1f 20 03 d5 e8 07 41 b9 1f f1 00 71 c0 f9 ff 54 19 00 00 14',
        ),

    'vendor/lib64/libmtkcam_metastore.so': blob_fixup()
        .sig_replace(
            '56 28 01 94 e1 03 13 aa 58 28 01 94',
            '56 28 01 94 e1 03 13 aa 75 35 00 14',
        )
        .sig_replace(
            '80 04 00 54 e0 83 02 91 e1 03 1f 2a 02 80 80 52 b0 f1 00 94 44 fc ff f0 63 fc ff b0 84 98 23 91 e8 3f 80 52 63 c4 04 91 e0 83 02 91 01 80 80 52 02 80 80 52 85 0b 82 52 e6 03 04 aa e7 03 13 2a f6 13 00 b9 f4 0b 00 b9 e8 03 00 b9 f1 c1 ff 97 00 02 f8 37 e8 01 00 d0 08 59 45 f9 ff 7f 12 39 c2 fc ff b0 61 00 82 52 e5 03 00 2a 08 01 40 f9 42 d0 11 91 e4 83 02 91 01 20 a0 72 a3 00 80 52 09 01 40 f9 e0 03 08 aa 29 0d 40 f9',
            '24 00 00 14 e3 f2 00 94 e8 43 00 91 e0 03 13 aa 81 00 80 52 01 01 b0 72 e2 03 1f 2a cd f1 00 94 e0 43 00 91 cf f1 00 94 e0 08 00 35 e0 43 00 91 ac f1 00 94 e8 43 00 91 e0 03 13 aa 81 02 80 52 21 00 a0 72 e2 03 1f 2a c2 f1 00 94 e0 43 00 91 c4 f1 00 94 80 07 00 35 88 07 80 52 e8 0f 00 b9 e0 43 00 91 e1 33 00 91 8a f1 00 94 e0 43 00 91 e1 33 00 91 87 f1 00 94 2e 00 00 14 1f 20 03 d5 1f 20 03 d5 1f 20 03 d5 1f 20 03 d5',
        )
        .sig_replace(
            '80 dd ff 54 e0 83 02 91 e1 03 1f 2a 02 80 80 52 65 f1 00 94 a3 fc ff d0 44 fc ff f0 63 20 23 91 84 98 23 91',
            'ec fe ff 17 e0 03 13 aa 81 02 80 52 21 00 a0 72 e2 43 00 91 5c f1 00 94 e0 43 00 91 66 f1 00 94 3a ca ff 17',
        ),
}

module = ExtractUtilsModule(
    'zircon',
    'xiaomi',
    lib_fixups=lib_fixups,
    blob_fixups=blob_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()

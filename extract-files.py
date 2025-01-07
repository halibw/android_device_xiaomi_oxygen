#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2016 The CyanogenMod Project
# SPDX-FileCopyrightText: 2017-2026 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from pathlib import Path
from shutil import copyfile

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.main import ExtractUtils, ExtractUtilsModule


def migrate_system_libs(vendor_path):
    # Bash stored pinned system libraries without the partition prefix.
    blobs = Path(vendor_path) / 'proprietary'
    for name in ('libFileMux.so', 'libOmxMux.so'):
        old = blobs / 'lib' / name
        new = blobs / 'system/lib' / name
        if old.is_file() and not new.exists():
            new.parent.mkdir(parents=True, exist_ok=True)
            copyfile(old, new)


def fix_goodix_screen_state(ctx, file, file_path, **kwargs):
    # Always assume the screen is interactive. Accept already patched blobs.
    path = Path(file_path)
    data = path.read_bytes()
    for original, patched in (
        ('E6 DB FF 97 60 02 00 B9', '20 00 80 D2 20 00 80 D2'),
        ('91 D2 FF 97 3C D3 FF 97', '91 D2 FF 97 20 00 80 52'),
    ):
        replacement = bytes.fromhex(patched)
        data = data.replace(bytes.fromhex(original), replacement)
        if data.count(replacement) != 1:
            raise ValueError(
                f'{file_path}: expected exactly one Goodix signature {patched}'
            )
    path.write_bytes(data)


blob_fixups: blob_fixups_user_type = {
    'system_ext/lib64/lib-imsvideocodec.so': blob_fixup()
        .add_needed('libims-shim.so'),
    'vendor/bin/mm-qcamera-daemon': blob_fixup()
        .binary_regex_replace(b'/data/misc/camera/cam_socket', b'/data/vendor/qcam/cam_socket'),
    'vendor/etc/seccomp_policy/atfwd@2.0.policy': blob_fixup()
        .regex_replace(r'(?ms)\A(?!.*^gettid:)(.*?^getpid: 1)$', r'\1\ngettid: 1'),
    (
        'vendor/lib/libmmcamera2_cpp_module.so',
        'vendor/lib/libmmcamera2_dcrf.so',
        'vendor/lib/libmmcamera2_iface_modules.so',
        'vendor/lib/libmmcamera2_imglib_modules.so',
        'vendor/lib/libmmcamera2_mct.so',
        'vendor/lib/libmmcamera2_pproc_modules.so',
        'vendor/lib/libmmcamera2_q3a_core.so',
        'vendor/lib/libmmcamera2_sensor_modules.so',
        'vendor/lib/libmmcamera2_stats_algorithm.so',
        'vendor/lib/libmmcamera2_stats_modules.so',
        'vendor/lib/libmmcamera_dbg.so',
        'vendor/lib/libmmcamera_imglib.so',
        'vendor/lib/libmmcamera_pdafcamif.so',
        'vendor/lib/libmmcamera_pdaf.so',
        'vendor/lib/libmmcamera_tintless_algo.so',
        'vendor/lib/libmmcamera_tintless_bg_pca_algo.so',
        'vendor/lib/libmmcamera_tuning.so',
    ): blob_fixup()
        .binary_regex_replace(b'/data/misc/camera/', b'/data/vendor/qcam/'),
    'vendor/lib/libmmcamera2_sensor_modules.so': blob_fixup()
        .binary_regex_replace(b'/system/etc/camera', b'/vendor/etc/camera'),
    'vendor/lib/libmmcamera_dbg.so': blob_fixup()
        .binary_regex_replace(rb'persist\.camera\.debug\.logfile', b'persist.vendor.camera.dbglog'),
    'vendor/lib/libmmcamera2_stats_modules.so': blob_fixup()
        .replace_needed('libandroid.so', 'libshims_android.so')
        .replace_needed('libgui.so', 'libwui.so'),
    'vendor/lib/libmmcamera_ppeiscore.so': blob_fixup()
        .add_needed('libshims_ui.so')
        .replace_needed('libgui.so', 'libwui.so'),
    'vendor/lib/libmpbase.so': blob_fixup()
        .remove_needed('libandroid.so'),
    (
        'vendor/lib/libFaceGrade.so',
        'vendor/lib/libchromaflash.so',
        'vendor/lib/libmmcamera_hdr_gb_lib.so',
        'vendor/lib/libmorpho_easy_hdr.so',
        'vendor/lib/libmorpho_group_portrait.so',
        'vendor/lib/libmorpho_hdr_checker.so',
        'vendor/lib/libmorpho_panorama_gp.so',
        'vendor/lib/libmpbase.so',
        'vendor/lib/liboptizoom.so',
        'vendor/lib/libseemore.so',
        'vendor/lib/libtrueportrait.so',
        'vendor/lib/libts_detected_face_hal.so',
        'vendor/lib/libts_face_beautify_hal.so',
        'vendor/lib/libubifocus.so',
        'vendor/lib64/libgf_algo.so',
    ): blob_fixup()
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    'vendor/lib64/lib_fpc_tac_shared.so': blob_fixup()
        .add_needed('libshims_binder.so'),
    'vendor/lib64/libgf_hal.so': blob_fixup()
        .call(fix_goodix_screen_state, need_tmp_dir=False),
    'vendor/lib64/libvendor.goodix.hardware.fingerprint@1.0-service.so': blob_fixup()
        .remove_needed('libprotobuf-cpp-lite.so'),
    'vendor/lib64/libvendor.goodix.hardware.fingerprint@1.0.so': blob_fixup()
        .remove_needed('libprotobuf-cpp-lite.so')
        .replace_needed('libhidlbase-vendor.so', 'libhidlbase-v32.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'oxygen',
    'xiaomi',
    blob_fixups=blob_fixups,
    check_elf=False,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    migrate_system_libs(module.vendor_path)
    utils.run()

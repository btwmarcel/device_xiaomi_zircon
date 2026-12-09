//
// SPDX-FileCopyrightText: The LineageOS Project
// SPDX-License-Identifier: Apache-2.0
//

#define LOG_TAG "ShimCamY16"

#include <dlfcn.h>
#include <log/log.h>
#include <stdint.h>
#include <string.h>

namespace NSCam {

template <typename T>
struct Type2Type {
    using OriginalType = T;
};

struct IMetadata {
    struct alignas(16) IEntry {
        uint8_t opaque[64];
        IEntry() { memset(opaque, 0, sizeof(opaque)); }
        ~IEntry();
        uint32_t count() const;
        bool isEmpty() const;
        template <typename T>
        T itemAt(uint32_t index, Type2Type<T>) const;
        template <typename T, typename U>
        void push_back(const T& item, Type2Type<U>);
    };

    IEntry entryFor(uint32_t tag, int isTakeAway = 0) const;
    int update(uint32_t tag, const IEntry& entry);
};

}  // namespace NSCam

struct ScalerSizeParam;

struct CameraPlatformInfoXiaomi {
    __attribute__((visibility("default"))) void updateStreamConfigurationXiaomi(
            NSCam::IMetadata& meta, ScalerSizeParam& param);
};

namespace {

constexpr uint32_t TAG_ANDROID_SCALER_AVAILABLE_STREAM_CONFIGURATIONS = 0x000d000a;
constexpr uint32_t TAG_ANDROID_SCALER_AVAILABLE_MIN_FRAME_DURATIONS = 0x000d000b;
constexpr uint32_t TAG_ANDROID_SCALER_AVAILABLE_STALL_DURATIONS = 0x000d000c;
constexpr uint32_t TAG_XIAOMI_SCALER_AVAILABLE_STREAM_CONFIGURATIONS = 0x9101001e;
constexpr int32_t HAL_PIXEL_FORMAT_Y16 = 0x20363159;

using FnUpdateXiaomi = void (*)(CameraPlatformInfoXiaomi*, NSCam::IMetadata&, ScalerSizeParam&);
using FnEntryFor = NSCam::IMetadata::IEntry (*)(const NSCam::IMetadata*, uint32_t, int);
using FnUpdate = int (*)(NSCam::IMetadata*, uint32_t, const NSCam::IMetadata::IEntry&);
using FnIEntryDtor = void (*)(NSCam::IMetadata::IEntry*);
using FnIEntryCount = uint32_t (*)(const NSCam::IMetadata::IEntry*);
using FnIEntryIsEmpty = bool (*)(const NSCam::IMetadata::IEntry*);
using FnIEntryItemAtI32 = int32_t (*)(const NSCam::IMetadata::IEntry*, uint32_t,
                                      NSCam::Type2Type<int32_t>);
using FnIEntryPushBackI32 = void (*)(NSCam::IMetadata::IEntry*, const int32_t&,
                                     NSCam::Type2Type<int32_t>);
using FnIEntryPushBackI64 = void (*)(NSCam::IMetadata::IEntry*, const int64_t&,
                                     NSCam::Type2Type<int64_t>);

struct MetaFuncs {
    FnEntryFor entryFor = nullptr;
    FnUpdate update = nullptr;
    FnIEntryDtor dtor = nullptr;
    FnIEntryCount count = nullptr;
    FnIEntryIsEmpty isEmpty = nullptr;
    FnIEntryItemAtI32 itemAtI32 = nullptr;
    FnIEntryPushBackI32 pushBackI32 = nullptr;
    FnIEntryPushBackI64 pushBackI64 = nullptr;
    bool loaded = false;

    bool init() {
        if (loaded) {
            return entryFor && update && dtor && count && isEmpty && itemAtI32 && pushBackI32 &&
                   pushBackI64;
        }
        loaded = true;
        void* h = dlopen("libmtkcam_metadata.so", RTLD_NOLOAD | RTLD_NOW);
        if (!h) h = dlopen("libmtkcam_metadata.so", RTLD_NOW);
        if (!h) {
            ALOGE("Failed to open libmtkcam_metadata.so: %s", dlerror());
            return false;
        }
        entryFor = reinterpret_cast<FnEntryFor>(dlsym(h, "_ZNK5NSCam9IMetadata8entryForEji"));
        update = reinterpret_cast<FnUpdate>(
                dlsym(h, "_ZN5NSCam9IMetadata6updateEjRKNS0_6IEntryE"));
        dtor = reinterpret_cast<FnIEntryDtor>(dlsym(h, "_ZN5NSCam9IMetadata6IEntryD1Ev"));
        count = reinterpret_cast<FnIEntryCount>(dlsym(h, "_ZNK5NSCam9IMetadata6IEntry5countEv"));
        isEmpty = reinterpret_cast<FnIEntryIsEmpty>(
                dlsym(h, "_ZNK5NSCam9IMetadata6IEntry7isEmptyEv"));
        itemAtI32 = reinterpret_cast<FnIEntryItemAtI32>(
                dlsym(h, "_ZNK5NSCam9IMetadata6IEntry6itemAtIiEET_jNS_9Type2TypeIS3_EE"));
        pushBackI32 = reinterpret_cast<FnIEntryPushBackI32>(
                dlsym(h, "_ZN5NSCam9IMetadata6IEntry9push_backIiiEEvRKT_NS_9Type2TypeIT0_EE"));
        pushBackI64 = reinterpret_cast<FnIEntryPushBackI64>(
                dlsym(h, "_ZN5NSCam9IMetadata6IEntry9push_backIllEEvRKT_NS_9Type2TypeIT0_EE"));
        return entryFor && update && dtor && count && isEmpty && itemAtI32 && pushBackI32 &&
               pushBackI64;
    }
};

MetaFuncs gMeta;

}  // namespace

NSCam::IMetadata::IEntry::~IEntry() {
    if (gMeta.dtor) {
        gMeta.dtor(this);
    }
}

void CameraPlatformInfoXiaomi::updateStreamConfigurationXiaomi(NSCam::IMetadata& meta,
                                                               ScalerSizeParam& param) {
    static FnUpdateXiaomi realFn = nullptr;
    if (!realFn) {
        void* h = dlopen("libcameraplatforminfoxiaomi.so", RTLD_NOLOAD | RTLD_NOW);
        if (!h) h = dlopen("libcameraplatforminfoxiaomi.so", RTLD_NOW);
        if (h) {
            realFn = reinterpret_cast<FnUpdateXiaomi>(dlsym(
                    h,
                    "_ZN24CameraPlatformInfoXiaomi31updateStreamConfigurationXiaomiERN5NSCam9IMetadataER15ScalerSizeParam"));
        }
    }
    if (!realFn) {
        ALOGE("Failed to resolve real updateStreamConfigurationXiaomi");
        return;
    }

    realFn(this, meta, param);

    if (!gMeta.init()) {
        ALOGE("Failed to resolve libmtkcam_metadata.so symbols");
        return;
    }

    NSCam::IMetadata::IEntry miEntry =
            gMeta.entryFor(&meta, TAG_XIAOMI_SCALER_AVAILABLE_STREAM_CONFIGURATIONS, 0);
    if (gMeta.isEmpty(&miEntry)) return;

    NSCam::IMetadata::IEntry stdEntry =
            gMeta.entryFor(&meta, TAG_ANDROID_SCALER_AVAILABLE_STREAM_CONFIGURATIONS, 0);
    if (gMeta.isEmpty(&stdEntry)) return;

    uint32_t stdCount = gMeta.count(&stdEntry);
    for (uint32_t i = 0; i + 3 < stdCount; i += 4) {
        if (gMeta.itemAtI32(&stdEntry, i, {}) == HAL_PIXEL_FORMAT_Y16) {
            return;
        }
    }

    NSCam::IMetadata::IEntry minDurEntry =
            gMeta.entryFor(&meta, TAG_ANDROID_SCALER_AVAILABLE_MIN_FRAME_DURATIONS, 0);
    NSCam::IMetadata::IEntry stallDurEntry =
            gMeta.entryFor(&meta, TAG_ANDROID_SCALER_AVAILABLE_STALL_DURATIONS, 0);

    uint32_t miCount = gMeta.count(&miEntry);
    uint32_t added = 0;
    for (uint32_t i = 0; i + 3 < miCount; i += 4) {
        int32_t fmt = gMeta.itemAtI32(&miEntry, i, {});
        if (fmt != HAL_PIXEL_FORMAT_Y16) continue;

        int32_t w = gMeta.itemAtI32(&miEntry, i + 1, {});
        int32_t h = gMeta.itemAtI32(&miEntry, i + 2, {});
        int32_t dir = gMeta.itemAtI32(&miEntry, i + 3, {});

        gMeta.pushBackI32(&stdEntry, fmt, {});
        gMeta.pushBackI32(&stdEntry, w, {});
        gMeta.pushBackI32(&stdEntry, h, {});
        gMeta.pushBackI32(&stdEntry, dir, {});

        if (!gMeta.isEmpty(&minDurEntry)) {
            int64_t fmt64 = fmt, w64 = w, h64 = h, dur64 = 33333333;
            gMeta.pushBackI64(&minDurEntry, fmt64, {});
            gMeta.pushBackI64(&minDurEntry, w64, {});
            gMeta.pushBackI64(&minDurEntry, h64, {});
            gMeta.pushBackI64(&minDurEntry, dur64, {});
        }
        if (!gMeta.isEmpty(&stallDurEntry)) {
            int64_t fmt64 = fmt, w64 = w, h64 = h, stall64 = 0;
            gMeta.pushBackI64(&stallDurEntry, fmt64, {});
            gMeta.pushBackI64(&stallDurEntry, w64, {});
            gMeta.pushBackI64(&stallDurEntry, h64, {});
            gMeta.pushBackI64(&stallDurEntry, stall64, {});
        }
        added++;
    }

    if (added > 0) {
        gMeta.update(&meta, TAG_ANDROID_SCALER_AVAILABLE_STREAM_CONFIGURATIONS, stdEntry);
        if (!gMeta.isEmpty(&minDurEntry)) {
            gMeta.update(&meta, TAG_ANDROID_SCALER_AVAILABLE_MIN_FRAME_DURATIONS, minDurEntry);
        }
        if (!gMeta.isEmpty(&stallDurEntry)) {
            gMeta.update(&meta, TAG_ANDROID_SCALER_AVAILABLE_STALL_DURATIONS, stallDurEntry);
        }
        ALOGI("Added %u Y16 stream configurations to android.scaler.availableStreamConfigurations",
              added);
    }
}

/*
 * SPDX-FileCopyrightText: 2025 Paranoid Android
 * SPDX-FileCopyrightText: 2026 The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */

package com.xiaomi.mtb

import android.content.Context
import android.os.IBinder
import android.os.Parcel
import android.os.ServiceManager
import android.telephony.SubscriptionManager
import android.telephony.TelephonyManager
import android.util.Log
import java.util.concurrent.atomic.AtomicInteger

class EsimController private constructor(private val context: Context) {

    companion object {
        private const val TAG = "EsimController"
        private val DEBUG = Log.isLoggable(TAG, Log.DEBUG)

        private const val MTK_RADIO_EX_MODEM_DESCRIPTOR =
            "vendor.mediatek.hardware.mtkradioex.modem.IMtkRadioExModem"
        private const val MTK_RADIO_EX_MODEM_SLOT2 = "$MTK_RADIO_EX_MODEM_DESCRIPTOR/slot2"
        private const val TRANSACTION_SEND_REQUEST_STRINGS = IBinder.FIRST_CALL_TRANSACTION + 10
        private const val MIPC_SET_ESIM_STATE = "MIPC_SET_ESIM_STATE"

        @Volatile
        private var instance: EsimController? = null

        fun getInstance(context: Context): EsimController {
            return instance
                ?: synchronized(this) {
                    instance ?: EsimController(context.applicationContext).also { instance = it }
                }
        }
    }

    private val serial = AtomicInteger(1)

    fun getEsimActive(): Boolean {
        val subscriptionManager =
            context.getSystemService(Context.TELEPHONY_SUBSCRIPTION_SERVICE) as? SubscriptionManager
        val subscriptionInfoList = subscriptionManager?.activeSubscriptionInfoList ?: return false

        for (subscriptionInfo in subscriptionInfoList) {
            if (subscriptionInfo.isEmbedded) {
                if (DEBUG) {
                    Log.d(
                        TAG,
                        "Found eSIM profile: ${subscriptionInfo.displayName}, ${subscriptionInfo.carrierName}",
                    )
                }
                return true
            }
        }
        if (DEBUG) Log.d(TAG, "No eSIM profiles found.")
        return false
    }

    fun getEsimEnabled(): Boolean {
        val telephonyManager =
            context.getSystemService(Context.TELEPHONY_SERVICE) as? TelephonyManager ?: return false
        val slots = telephonyManager.uiccSlotsInfo ?: return false
        return slots.any { it.isEuicc }
    }

    fun setEsimEnabled(isEnabled: Boolean) {
        if (DEBUG) Log.d(TAG, "setEsimEnabled, isEnabled = $isEnabled")
        val binder = ServiceManager.checkService(MTK_RADIO_EX_MODEM_SLOT2)
        if (binder == null) {
            Log.e(TAG, "Failed to get service $MTK_RADIO_EX_MODEM_SLOT2")
            return
        }

        val data = Parcel.obtain()
        try {
            data.writeInterfaceToken(MTK_RADIO_EX_MODEM_DESCRIPTOR)
            data.writeInt(serial.getAndIncrement())
            data.writeStringArray(arrayOf(MIPC_SET_ESIM_STATE, if (isEnabled) "1" else "0"))
            data.writeInt(0)
            binder.transact(TRANSACTION_SEND_REQUEST_STRINGS, data, null, IBinder.FLAG_ONEWAY)
        } catch (e: Exception) {
            Log.e(TAG, "Failed to set eSIM state to $isEnabled", e)
        } finally {
            data.recycle()
        }
    }
}

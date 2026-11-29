package com.team.taskmanagementapp.util

import android.content.Context
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import com.team.taskmanagementapp.worker.DailySummaryWorker
import java.time.ZonedDateTime
import java.util.concurrent.TimeUnit

internal object DailySummaryScheduler {
    private const val WORK_NAME = "taskflow_daily_summary"

    fun setEnabled(context: Context, enabled: Boolean) {
        NotificationPreferences.setDailySummaryEnabled(context, enabled)
        sync(context)
        if (!enabled) NotificationHelper.cancelDailySummary(context)
    }

    fun sync(context: Context) {
        val manager = WorkManager.getInstance(context.applicationContext)
        if (!NotificationPreferences.dailySummaryEnabled(context)) {
            manager.cancelUniqueWork(WORK_NAME)
            return
        }

        // KEEP avoids postponing the overview every time the app is opened.
        // WorkManager persists this request across process death and device reboot.
        val request = PeriodicWorkRequestBuilder<DailySummaryWorker>(24, TimeUnit.HOURS)
            .setInitialDelay(
                DailySummaryTiming.initialDelayMillis(ZonedDateTime.now()),
                TimeUnit.MILLISECONDS
            )
            .build()
        manager.enqueueUniquePeriodicWork(WORK_NAME, ExistingPeriodicWorkPolicy.KEEP, request)
    }
}

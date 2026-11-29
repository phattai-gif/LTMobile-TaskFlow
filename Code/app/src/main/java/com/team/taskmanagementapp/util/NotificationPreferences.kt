package com.team.taskmanagementapp.util

import android.content.Context

/** App-level choices are separate from Android's notification permission. */
internal object NotificationPreferences {
    private const val FILE_NAME = "taskflow_notifications"
    private const val TASK_REMINDERS = "task_reminders_enabled"
    private const val DAILY_SUMMARY = "daily_summary_enabled"

    private fun preferences(context: Context) =
        context.applicationContext.getSharedPreferences(FILE_NAME, Context.MODE_PRIVATE)

    fun taskRemindersEnabled(context: Context): Boolean =
        preferences(context).getBoolean(TASK_REMINDERS, true)

    fun setTaskRemindersEnabled(context: Context, enabled: Boolean) {
        preferences(context).edit().putBoolean(TASK_REMINDERS, enabled).apply()
    }

    fun dailySummaryEnabled(context: Context): Boolean =
        preferences(context).getBoolean(DAILY_SUMMARY, false)

    fun setDailySummaryEnabled(context: Context, enabled: Boolean) {
        preferences(context).edit().putBoolean(DAILY_SUMMARY, enabled).apply()
    }
}

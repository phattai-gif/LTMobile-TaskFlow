package com.team.taskmanagementapp.util

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.os.Build
import android.util.Log
import com.team.taskmanagementapp.MainActivity
import com.team.taskmanagementapp.receiver.AlarmReceiver

internal object AlarmScheduler {
    const val ACTION_REMINDER = "com.team.taskmanagementapp.action.TASK_REMINDER"
    const val ACTION_TASK_DUE = "com.team.taskmanagementapp.action.TASK_DUE"
    const val EXTRA_TASK_ID = "task_id"
    const val EXTRA_TRIGGER_AT = "trigger_at"
    private const val DUE_REQUEST_OFFSET = 1_000_000
    private const val TAG = "AlarmScheduler"

    fun schedule(context: Context, taskId: Int, triggerAt: Long): Boolean =
        scheduleAlarm(context, taskId, taskId, ACTION_REMINDER, triggerAt)

    fun scheduleDue(context: Context, taskId: Int, dueAt: Long): Boolean =
        scheduleAlarm(context, taskId, taskId + DUE_REQUEST_OFFSET, ACTION_TASK_DUE, dueAt)

    private fun scheduleAlarm(
        context: Context,
        taskId: Int,
        requestCode: Int,
        action: String,
        triggerAt: Long
    ): Boolean {
        if (triggerAt <= System.currentTimeMillis()) return false

        val manager = context.getSystemService(AlarmManager::class.java) ?: return false
        val alarm = PendingIntent.getBroadcast(
            context,
            requestCode,
            alarmIntent(context, action).apply {
                putExtra(EXTRA_TASK_ID, taskId)
                putExtra(EXTRA_TRIGGER_AT, triggerAt)
            },
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        ) ?: return false

        return try {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S || manager.canScheduleExactAlarms()) {
                try {
                    val showIntent = PendingIntent.getActivity(
                        context,
                        requestCode,
                        Intent(context, MainActivity::class.java),
                        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
                    )
                    manager.setAlarmClock(AlarmManager.AlarmClockInfo(triggerAt, showIntent), alarm)
                    return true
                } catch (_: SecurityException) {
                    // The permission may have been revoked after it was checked.
                }
            }
            manager.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, alarm)
            true
        } catch (error: RuntimeException) {
            Log.w(TAG, "Could not schedule $action for task $taskId", error)
            false
        }
    }

    fun cancel(context: Context, taskId: Int) {
        cancelAlarm(context, taskId, ACTION_REMINDER)
        cancelAlarm(context, taskId + DUE_REQUEST_OFFSET, ACTION_TASK_DUE)
    }

    fun cancelReminder(context: Context, taskId: Int) {
        cancelAlarm(context, taskId, ACTION_REMINDER)
    }

    fun cancelDue(context: Context, taskId: Int) {
        cancelAlarm(context, taskId + DUE_REQUEST_OFFSET, ACTION_TASK_DUE)
    }

    private fun cancelAlarm(context: Context, requestCode: Int, action: String) {
        val alarm = PendingIntent.getBroadcast(
            context,
            requestCode,
            alarmIntent(context, action),
            PendingIntent.FLAG_NO_CREATE or PendingIntent.FLAG_IMMUTABLE
        ) ?: return
        context.getSystemService(AlarmManager::class.java)?.cancel(alarm)
        alarm.cancel()
    }

    private fun alarmIntent(context: Context, action: String) =
        Intent(context, AlarmReceiver::class.java).setAction(action)
}

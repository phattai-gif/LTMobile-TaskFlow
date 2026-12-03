package com.team.taskmanagementapp.util

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import com.team.taskmanagementapp.MainActivity
import com.team.taskmanagementapp.R
import com.team.taskmanagementapp.data.local.entity.Task

internal object NotificationHelper {
    private const val CHANNEL_ID = "task_reminders_v2"
    private const val STREAK_CHANNEL_ID = "streak_protection_channel"
    private const val PREFS_NAME = "taskflow_notification_prefs"
    private const val KEY_TASK_REMINDERS_ENABLED = "task_reminders_enabled"

    fun isTaskRemindersEnabled(context: Context): Boolean {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        return prefs.getBoolean(KEY_TASK_REMINDERS_ENABLED, true)
    }

    fun setTaskRemindersEnabled(context: Context, enabled: Boolean) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().putBoolean(KEY_TASK_REMINDERS_ENABLED, enabled).commit()
        TaskReminderRecovery.syncNow(context)
    }

    fun ensureChannelsCreated(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val manager = context.getSystemService(NotificationManager::class.java) ?: return
        manager.deleteNotificationChannel("task_reminders")

        val taskChannel = NotificationChannel(
            CHANNEL_ID,
            context.getString(R.string.task_reminder_channel),
            NotificationManager.IMPORTANCE_HIGH
        ).apply {
            description = context.getString(R.string.task_reminder_message)
            enableVibration(true)
        }
        manager.createNotificationChannel(taskChannel)

        val streakChannel = NotificationChannel(
            STREAK_CHANNEL_ID,
            "Streak Protection",
            NotificationManager.IMPORTANCE_HIGH
        ).apply {
            description = "Reminders to maintain your active daily streak"
        }
        manager.createNotificationChannel(streakChannel)
    }

    fun showReminder(context: Context, task: Task) {
        if (!isTaskRemindersEnabled(context)) return
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
                PackageManager.PERMISSION_GRANTED
        ) {
            return
        }

        val manager = context.getSystemService(NotificationManager::class.java) ?: return
        if (!manager.areNotificationsEnabled()) return
        ensureChannelsCreated(context)

        val openApp = PendingIntent.getActivity(
            context,
            task.id + 1000,
            Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            },
            PendingIntent.FLAG_IMMUTABLE
        )
        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_nav_calendar)
            .setContentTitle("🔔 ${task.title}")
            .setContentText(context.getString(R.string.task_reminder_message))
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setDefaults(NotificationCompat.DEFAULT_ALL)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setContentIntent(openApp)
            .setAutoCancel(true)
            .build()
        manager.notify(task.id, notification)
    }

    fun showOverdueNotification(context: Context, task: Task) {
        if (!isTaskRemindersEnabled(context)) return
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
                PackageManager.PERMISSION_GRANTED
        ) {
            return
        }

        val manager = context.getSystemService(NotificationManager::class.java) ?: return
        if (!manager.areNotificationsEnabled()) return
        ensureChannelsCreated(context)

        val openApp = PendingIntent.getActivity(
            context,
            task.id + 2000,
            Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            },
            PendingIntent.FLAG_IMMUTABLE
        )
        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_nav_calendar)
            .setContentTitle("⏰ ${task.title}")
            .setContentText(context.getString(R.string.task_due_message))
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setDefaults(NotificationCompat.DEFAULT_ALL)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setContentIntent(openApp)
            .setAutoCancel(true)
            .build()
        manager.notify(-task.id - 2000, notification)
    }

    fun showStreakProtectionReminder(context: Context, currentStreak: Int) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
                PackageManager.PERMISSION_GRANTED
        ) {
            return
        }

        val manager = context.getSystemService(NotificationManager::class.java) ?: return
        if (!manager.areNotificationsEnabled()) return
        ensureChannelsCreated(context)

        val openApp = PendingIntent.getActivity(
            context,
            9998,
            Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            },
            PendingIntent.FLAG_IMMUTABLE
        )

        val notification = NotificationCompat.Builder(context, STREAK_CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_nav_calendar)
            .setContentTitle("Bảo vệ chuỗi Streak của bạn! 🔥")
            .setContentText("Bạn đang có chuỗi $currentStreak ngày! Đừng quên hoàn thành công việc hôm nay nhé.")
            .setStyle(
                NotificationCompat.BigTextStyle().bigText(
                    "Bạn đang giữ chuỗi $currentStreak ngày liên tiếp! Hãy hoàn thành ít nhất một task hôm nay để duy trì thành tích nhé."
                )
            )
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setDefaults(NotificationCompat.DEFAULT_ALL)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setContentIntent(openApp)
            .setAutoCancel(true)
            .build()

        manager.notify(99999, notification)
    }
}

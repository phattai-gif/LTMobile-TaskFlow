package com.team.taskmanagementapp.worker

import android.content.Context
import android.util.Log
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.team.taskmanagementapp.data.local.db.AppDatabase
import com.team.taskmanagementapp.util.DailyTaskSummary
import com.team.taskmanagementapp.util.NotificationHelper
import com.team.taskmanagementapp.util.NotificationPreferences
import kotlinx.coroutines.CancellationException

class DailySummaryWorker(context: Context, parameters: WorkerParameters) :
    CoroutineWorker(context, parameters) {

    override suspend fun doWork(): Result {
        if (!NotificationPreferences.dailySummaryEnabled(applicationContext)) return Result.success()
        return try {
            val tasks = AppDatabase.getInstance(applicationContext).taskDao().getAllTasksSync()
            // The helper checks the latest preference again in case it was disabled during the read.
            NotificationHelper.showDailySummary(applicationContext, DailyTaskSummary.from(tasks))
            Result.success()
        } catch (error: CancellationException) {
            throw error
        } catch (error: Exception) {
            Log.e("DailySummaryWorker", "Could not read tasks for the daily summary", error)
            Result.retry()
        }
    }
}

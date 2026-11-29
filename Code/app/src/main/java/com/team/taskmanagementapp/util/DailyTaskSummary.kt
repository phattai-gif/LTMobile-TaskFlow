package com.team.taskmanagementapp.util

import com.team.taskmanagementapp.data.local.entity.Task
import com.team.taskmanagementapp.data.model.enums.TaskStatus
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

internal data class DailyTaskSummary(
    val dueToday: Int,
    val overdueFromEarlierDays: Int,
    val completedToday: Int
) {
    companion object {
        fun from(
            tasks: List<Task>,
            today: LocalDate = LocalDate.now(),
            zone: ZoneId = ZoneId.systemDefault()
        ): DailyTaskSummary {
            var dueToday = 0
            var overdue = 0
            var completedToday = 0
            for (task in tasks) {
                val completed = task.isCompleted || task.status == TaskStatus.COMPLETED
                if (completed) {
                    // Imported legacy tasks may have no recorded completion date.
                    val completedAt = task.completedAt
                    if (completedAt != null && completedAt > 0 &&
                        Instant.ofEpochMilli(completedAt).atZone(zone).toLocalDate() == today
                    ) {
                        completedToday++
                    }
                } else if (!task.isPaused && task.dueDate > 0) {
                    val dueDay = Instant.ofEpochMilli(task.dueDate).atZone(zone).toLocalDate()
                    when {
                        dueDay == today -> dueToday++
                        dueDay.isBefore(today) -> overdue++
                    }
                }
            }
            return DailyTaskSummary(dueToday, overdue, completedToday)
        }
    }
}

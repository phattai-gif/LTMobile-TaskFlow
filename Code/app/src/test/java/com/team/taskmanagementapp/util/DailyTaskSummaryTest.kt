package com.team.taskmanagementapp.util

import com.team.taskmanagementapp.data.local.entity.Task
import com.team.taskmanagementapp.data.model.enums.Priority
import com.team.taskmanagementapp.data.model.enums.TaskStatus
import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

class DailyTaskSummaryTest {
    private val zone = ZoneId.of("Asia/Ho_Chi_Minh")
    private val today = LocalDate.of(2026, 11, 30)

    @Test
    fun emptyDatabaseHasZeroCounts() {
        assertEquals(DailyTaskSummary(0, 0, 0), summary(emptyList()))
    }

    @Test
    fun countsTodaysAndEarlierUnfinishedTasksWithoutIncludingFutureOrUnscheduledTasks() {
        val tasks = listOf(
            task(today),
            task(today).copy(status = TaskStatus.IN_PROGRESS),
            task(today.minusDays(1)),
            task(today.plusDays(1)),
            task(today).copy(dueDate = 0)
        )
        assertEquals(DailyTaskSummary(2, 1, 0), summary(tasks))
    }

    @Test
    fun eitherCompletionFlagOrStatusExcludesTaskFromPendingCounts() {
        val tasks = listOf(
            task(today).copy(isCompleted = true, completedAt = timestamp(today)),
            task(today.minusDays(1)).copy(status = TaskStatus.COMPLETED, completedAt = timestamp(today))
        )
        assertEquals(DailyTaskSummary(0, 0, 2), summary(tasks))
    }

    @Test
    fun completionUsesRecordedEventRatherThanDueDateOrLastEdit() {
        val tasks = listOf(
            task(today).copy(isCompleted = true, completedAt = null, updatedAt = timestamp(today)),
            task(today).copy(isCompleted = true, completedAt = timestamp(today.minusDays(1))),
            task(today).copy(isCompleted = true, completedAt = timestamp(today.plusDays(1))),
            task(today.minusDays(10)).copy(isCompleted = true, completedAt = timestamp(today))
        )
        assertEquals(DailyTaskSummary(0, 0, 1), summary(tasks))
    }

    @Test
    fun pausedTasksAreNotCountedAsPendingButRecordedCompletionsRemainValid() {
        val tasks = listOf(
            task(today).copy(isPaused = true),
            task(today.minusDays(1)).copy(isPaused = true),
            task(today).copy(isPaused = true, isCompleted = true, completedAt = timestamp(today))
        )
        assertEquals(DailyTaskSummary(0, 0, 1), summary(tasks))
    }

    @Test
    fun datesUseTheDevicesLocalDayAcrossUtcMidnight() {
        val tasks = listOf(
            task(today).copy(dueDate = Instant.parse("2026-11-29T18:00:00Z").toEpochMilli()),
            task(today).copy(dueDate = Instant.parse("2026-11-29T16:59:59Z").toEpochMilli()),
            task(today).copy(
                isCompleted = true,
                completedAt = Instant.parse("2026-11-29T18:00:00Z").toEpochMilli()
            )
        )
        assertEquals(DailyTaskSummary(1, 1, 1), summary(tasks))
    }

    private fun summary(tasks: List<Task>) = DailyTaskSummary.from(tasks, today, zone)

    private fun task(day: LocalDate) = Task(
        title = "Task",
        description = "",
        dueDate = timestamp(day),
        dueTime = timestamp(day),
        priority = Priority.MEDIUM
    )

    private fun timestamp(day: LocalDate) = day.atTime(12, 0).atZone(zone).toInstant().toEpochMilli()
}

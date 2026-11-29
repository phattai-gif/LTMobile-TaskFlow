package com.team.taskmanagementapp.util

import java.time.Duration
import java.time.ZonedDateTime

internal object DailySummaryTiming {
    /** The first overview is requested for the next local morning, at 08:00. */
    fun initialDelayMillis(now: ZonedDateTime): Long {
        val thisMorning = now.toLocalDate().atTime(8, 0).atZone(now.zone)
        val nextMorning = if (thisMorning.isAfter(now)) {
            thisMorning
        } else {
            now.toLocalDate().plusDays(1).atTime(8, 0).atZone(now.zone)
        }
        return Duration.between(now, nextMorning).toMillis()
    }
}

package com.team.taskmanagementapp.util

import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.Duration
import java.time.ZonedDateTime

class DailySummaryTimingTest {
    @Test
    fun enablingBeforeEightSchedulesTheSameMorning() {
        assertDelay("2026-11-30T07:50:00+07:00[Asia/Ho_Chi_Minh]", Duration.ofMinutes(10))
    }

    @Test
    fun enablingAtEightStartsOnTheNextDay() {
        assertDelay("2026-11-30T08:00:00+07:00[Asia/Ho_Chi_Minh]", Duration.ofHours(24))
    }

    @Test
    fun enablingAfterEightSchedulesTheNextMorning() {
        assertDelay("2026-11-30T23:30:00+07:00[Asia/Ho_Chi_Minh]", Duration.ofMinutes(510))
    }

    @Test
    fun nextMorningRespectsTheShortDayAtDaylightSavingStart() {
        assertDelay("2026-03-28T08:00:00+01:00[Europe/Berlin]", Duration.ofHours(23))
    }

    @Test
    fun nextMorningRespectsTheLongDayAtDaylightSavingEnd() {
        assertDelay("2026-10-24T08:00:00+02:00[Europe/Berlin]", Duration.ofHours(25))
    }

    private fun assertDelay(now: String, expected: Duration) {
        assertEquals(expected.toMillis(), DailySummaryTiming.initialDelayMillis(ZonedDateTime.parse(now)))
    }
}

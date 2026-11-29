package com.team.taskmanagementapp.ui.settings

import android.Manifest
import android.content.ContextWrapper
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Settings as AndroidSettings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.core.animateFloatAsState
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import com.team.taskmanagementapp.util.BiometricAuthHelper
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.automirrored.outlined.Logout
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.outlined.AccessTime
import androidx.compose.material.icons.outlined.Dialpad
import androidx.compose.material.icons.outlined.FileDownload
import androidx.compose.material.icons.outlined.FileUpload
import androidx.compose.material.icons.outlined.Fingerprint
import androidx.compose.material.icons.outlined.Lock
import androidx.compose.material.icons.outlined.Notifications
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.google.firebase.auth.FirebaseAuth
import com.team.taskmanagementapp.R
import com.team.taskmanagementapp.ui.pin.PinScreenMode
import com.team.taskmanagementapp.ui.pin.SetPinScreen
import com.team.taskmanagementapp.ui.theme.TaskFlowPrimary
import com.team.taskmanagementapp.util.PinManager
import com.team.taskmanagementapp.util.DailySummaryScheduler
import com.team.taskmanagementapp.util.NotificationHelper
import com.team.taskmanagementapp.util.NotificationPreferences
import java.util.Locale

private enum class NotificationSetting { TASK_REMINDERS, DAILY_SUMMARY }

@Composable
fun SettingsScreen(
    modifier: Modifier = Modifier,
    onBack: () -> Unit = {},
    onLogout: () -> Unit = {},
    onNavigateToExport: () -> Unit = {},
    onNavigateToRestore: () -> Unit = {}
) {
    val context = LocalContext.current
    val fragmentActivity = remember(context) {
        context as? FragmentActivity
            ?: (context as? ContextWrapper)?.baseContext as? FragmentActivity
    }
    val pinManager = remember { PinManager.getInstance(context) }
    val auth = remember { FirebaseAuth.getInstance() }
    var currentUser by remember { mutableStateOf(auth.currentUser) }

    DisposableEffect(auth) {
        val listener = FirebaseAuth.AuthStateListener { fbAuth ->
            currentUser = fbAuth.currentUser
        }
        auth.addAuthStateListener(listener)
        onDispose {
            auth.removeAuthStateListener(listener)
        }
    }

    // Security & Preferences states
    var pinLockEnabled by remember { mutableStateOf(pinManager.isPinLockEnabled()) }
    var biometricEnabled by remember { mutableStateOf(pinManager.isBiometricEnabled()) }
    var taskRemindersEnabled by remember {
        mutableStateOf(NotificationPreferences.taskRemindersEnabled(context))
    }
    var dailySummaryEnabled by remember {
        mutableStateOf(NotificationPreferences.dailySummaryEnabled(context))
    }
    var notificationsAllowed by remember {
        mutableStateOf(NotificationHelper.areNotificationsAllowed(context))
    }
    var pendingNotificationSetting by rememberSaveable {
        mutableStateOf<NotificationSetting?>(null)
    }
    var showNotificationPermissionDialog by rememberSaveable { mutableStateOf(false) }
    val lifecycleOwner = LocalLifecycleOwner.current

    DisposableEffect(lifecycleOwner, context) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) {
                notificationsAllowed = NotificationHelper.areNotificationsAllowed(context)
            }
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }

    fun applyNotificationSetting(setting: NotificationSetting, enabled: Boolean) {
        when (setting) {
            NotificationSetting.TASK_REMINDERS -> {
                NotificationPreferences.setTaskRemindersEnabled(context, enabled)
                taskRemindersEnabled = enabled
            }
            NotificationSetting.DAILY_SUMMARY -> {
                DailySummaryScheduler.setEnabled(context, enabled)
                dailySummaryEnabled = enabled
            }
        }
    }

    val requestNotifications = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        notificationsAllowed = NotificationHelper.areNotificationsAllowed(context)
        val setting = pendingNotificationSetting
        pendingNotificationSetting = null
        if (granted && notificationsAllowed && setting != null) {
            applyNotificationSetting(setting, true)
        } else if (setting != null) {
            showNotificationPermissionDialog = true
        }
    }

    fun changeNotificationSetting(setting: NotificationSetting, enabled: Boolean) {
        notificationsAllowed = NotificationHelper.areNotificationsAllowed(context)
        when {
            !enabled || notificationsAllowed -> applyNotificationSetting(setting, enabled)
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
                    PackageManager.PERMISSION_GRANTED -> {
                pendingNotificationSetting = setting
                requestNotifications.launch(Manifest.permission.POST_NOTIFICATIONS)
            }
            else -> showNotificationPermissionDialog = true
        }
    }

    // Dialog & PIN Screen states
    var activePinMode by remember { mutableStateOf<PinScreenMode?>(null) }
    var showLogoutDialog by rememberSaveable { mutableStateOf(false) }
    var featureNoticeMessage by rememberSaveable { mutableStateOf<String?>(null) }

    if (showNotificationPermissionDialog) {
        AlertDialog(
            onDismissRequest = { showNotificationPermissionDialog = false },
            title = { Text(stringResource(R.string.notification_permission_title)) },
            text = { Text(stringResource(R.string.notification_permission_message)) },
            confirmButton = {
                TextButton(onClick = {
                    showNotificationPermissionDialog = false
                    try {
                        context.startActivity(
                            Intent(AndroidSettings.ACTION_APP_NOTIFICATION_SETTINGS)
                                .putExtra(AndroidSettings.EXTRA_APP_PACKAGE, context.packageName)
                        )
                    } catch (_: Exception) {
                        featureNoticeMessage = "Unable to open system notification settings."
                    }
                }) {
                    Text(stringResource(R.string.notification_open_settings))
                }
            },
            dismissButton = {
                TextButton(onClick = { showNotificationPermissionDialog = false }) { Text("Cancel") }
            }
        )
    }

    // Resolve Account Details
    val isGoogleAccount = remember(currentUser) {
        currentUser?.providerData?.any { it.providerId == "google.com" } == true
    }
    val resolvedEmail = remember(currentUser) {
        currentUser?.email?.takeIf { it.isNotBlank() }
            ?: if (currentUser != null) "" else "user@taskflow.app"
    }
    val resolvedName = remember(currentUser, resolvedEmail) {
        currentUser?.displayName?.takeIf { it.isNotBlank() }
            ?: run {
                val prefix = resolvedEmail.substringBefore('@')
                val words = prefix.split('.', '_', '-').filter { it.isNotBlank() }
                if (words.size > 1) {
                    words.joinToString(" ") { word ->
                        word.replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.getDefault()) else it.toString() }
                    }
                } else if (prefix.isNotBlank()) {
                    prefix.replaceFirstChar { if (it.isLowerCase()) it.titlecase(Locale.getDefault()) else it.toString() }
                } else {
                    "User"
                }
            }
    }
    val initials = remember(resolvedName, resolvedEmail) {
        getInitials(resolvedName, resolvedEmail)
    }

    if (showLogoutDialog) {
        AlertDialog(
            onDismissRequest = { showLogoutDialog = false },
            title = {
                Text(
                    text = "Log out",
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF111827)
                )
            },
            text = {
                Text(
                    text = "Are you sure you want to log out of your TaskFlow account?",
                    color = Color(0xFF4B5563)
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        showLogoutDialog = false
                        onLogout()
                    }
                ) {
                    Text(
                        text = "Log out",
                        color = Color(0xFFDC2626),
                        fontWeight = FontWeight.Bold
                    )
                }
            },
            dismissButton = {
                TextButton(onClick = { showLogoutDialog = false }) {
                    Text("Cancel", color = Color(0xFF6B7280))
                }
            }
        )
    }

    if (featureNoticeMessage != null) {
        AlertDialog(
            onDismissRequest = { featureNoticeMessage = null },
            title = { Text("Settings", fontWeight = FontWeight.Bold) },
            text = { Text(featureNoticeMessage.orEmpty()) },
            confirmButton = {
                TextButton(onClick = { featureNoticeMessage = null }) {
                    Text("OK", color = TaskFlowPrimary)
                }
            }
        )
    }

    if (activePinMode != null) {
        Dialog(
            onDismissRequest = { activePinMode = null },
            properties = DialogProperties(
                usePlatformDefaultWidth = false,
                dismissOnBackPress = true
            )
        ) {
            SetPinScreen(
                mode = activePinMode!!,
                onSuccess = {
                    val completedMode = activePinMode
                    activePinMode = null
                    when (completedMode) {
                        PinScreenMode.SET_NEW -> {
                            pinLockEnabled = true
                            featureNoticeMessage = "PIN lock has been enabled."
                        }
                        PinScreenMode.CHANGE -> {
                            featureNoticeMessage = "Security PIN updated successfully."
                        }
                        PinScreenMode.VERIFY_TO_DISABLE -> {
                            pinLockEnabled = false
                            featureNoticeMessage = "PIN lock has been disabled."
                        }
                        PinScreenMode.UNLOCK, null -> {}
                    }
                },
                onBack = { activePinMode = null }
            )
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .background(Color.White)
    ) {
        // ── Top Bar: Title ───────────────────────────────────────────────────
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 8.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = onBack) {
                Icon(
                    imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                    contentDescription = "Back",
                    tint = Color(0xFF64748B)
                )
            }
            Text(
                text = "Settings",
                fontSize = 20.sp,
                fontWeight = FontWeight.Medium,
                color = MaterialTheme.colorScheme.onSurface
            )
        }

        Column(
            modifier = Modifier
                .fillMaxSize()
                // Leave a clear area for the app's floating AI button above the bottom bar.
                .padding(bottom = 96.dp)
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 8.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            // ── Section 1: Security ───────────────────────────────────────────
            SettingsSectionHeader(title = "Security")
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = BorderStroke(1.dp, Color(0xFFD8D7E8)),
                elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
            ) {
                Column {
                    SettingsSwitchRow(
                        icon = Icons.Outlined.Lock,
                        title = "PIN Lock",
                        subtitle = if (pinLockEnabled) "Require a PIN when opening TaskFlow" else "Enable to protect your tasks with a PIN",
                        checked = pinLockEnabled,
                        onCheckedChange = { enable ->
                            if (enable) {
                                if (pinManager.hasPin()) {
                                    pinManager.setPinLockEnabled(true)
                                    pinLockEnabled = true
                                } else {
                                    activePinMode = PinScreenMode.SET_NEW
                                }
                            } else {
                                activePinMode = PinScreenMode.VERIFY_TO_DISABLE
                            }
                        }
                    )
                    HorizontalDivider(color = Color(0xFFF1F5F9), thickness = 1.dp)
                    SettingsClickableRow(
                        icon = Icons.Outlined.Dialpad,
                        title = "Change PIN",
                        subtitle = if (pinLockEnabled) "Create or update your security PIN" else "Enable PIN Lock to change your PIN",
                        enabled = pinLockEnabled,
                        onClick = {
                            if (pinLockEnabled) {
                                activePinMode = PinScreenMode.CHANGE
                            } else {
                                featureNoticeMessage = "Please turn on PIN Lock first."
                            }
                        }
                    )
                    HorizontalDivider(color = Color(0xFFF1F5F9), thickness = 1.dp)
                    SettingsSwitchRow(
                        icon = Icons.Outlined.Fingerprint,
                        iconTint = Color(0xFF2563EB),
                        title = "Biometric Unlock",
                        subtitle = "Unlock with fingerprint or face recognition",
                        checked = biometricEnabled,
                        onCheckedChange = { enable ->
                            if (enable) {
                                val status = BiometricAuthHelper.checkBiometricStatus(context)
                                when (status) {
                                    BiometricAuthHelper.BiometricStatus.NO_HARDWARE -> {
                                        featureNoticeMessage = "Biometric hardware is not available on this device."
                                    }
                                    BiometricAuthHelper.BiometricStatus.NOT_ENROLLED -> {
                                        featureNoticeMessage = "No biometric credentials enrolled in device Settings."
                                    }
                                    BiometricAuthHelper.BiometricStatus.HW_UNAVAILABLE -> {
                                        featureNoticeMessage = "Biometric sensor is currently unavailable."
                                    }
                                    BiometricAuthHelper.BiometricStatus.READY -> {
                                        if (fragmentActivity != null) {
                                            BiometricAuthHelper.showBiometricPrompt(
                                                activity = fragmentActivity,
                                                title = "Confirm Fingerprint",
                                                subtitle = "Scan your fingerprint to enable biometric unlock",
                                                negativeButtonText = "Cancel",
                                                onSuccess = {
                                                    biometricEnabled = true
                                                    pinManager.setBiometricEnabled(true)
                                                    featureNoticeMessage = "Biometric unlock enabled successfully."
                                                },
                                                onError = { _, errString ->
                                                    featureNoticeMessage = "Biometric verification failed: $errString"
                                                }
                                            )
                                        } else {
                                            biometricEnabled = true
                                            pinManager.setBiometricEnabled(true)
                                            featureNoticeMessage = "Biometric unlock enabled."
                                        }
                                    }
                                }
                            } else {
                                biometricEnabled = false
                                pinManager.setBiometricEnabled(false)
                                featureNoticeMessage = "Biometric unlock disabled."
                            }
                        }
                    )
                }
            }

            // ── Section 2: Notifications ──────────────────────────────────────
            SettingsSectionHeader(title = "Notifications", modifier = Modifier.padding(top = 20.dp))
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = BorderStroke(1.dp, Color(0xFFD8D7E8)),
                elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
            ) {
                Column {
                    SettingsSwitchRow(
                        icon = Icons.Outlined.Notifications,
                        title = "Task Reminders",
                        subtitle = "Get notified when tasks are due",
                        checked = taskRemindersEnabled,
                        onCheckedChange = {
                            changeNotificationSetting(NotificationSetting.TASK_REMINDERS, it)
                        }
                    )
                    HorizontalDivider(color = Color(0xFFF1F5F9), thickness = 1.dp)
                    SettingsSwitchRow(
                        icon = Icons.Outlined.AccessTime,
                        title = "Daily Summary",
                        subtitle = "Receive a daily overview of your tasks",
                        checked = dailySummaryEnabled,
                        onCheckedChange = {
                            changeNotificationSetting(NotificationSetting.DAILY_SUMMARY, it)
                        }
                    )
                }
            }
            if (!notificationsAllowed && (taskRemindersEnabled || dailySummaryEnabled)) {
                TextButton(onClick = { showNotificationPermissionDialog = true }) {
                    Text(stringResource(R.string.notification_permission_blocked), fontSize = 12.sp)
                }
            }

            // ── Section 3: Backup & Restore ───────────────────────────────────
            SettingsSectionHeader(title = "Backup & Restore", modifier = Modifier.padding(top = 20.dp))
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = BorderStroke(1.dp, Color(0xFFD8D7E8)),
                elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
            ) {
                Column {
                    SettingsClickableRow(
                        icon = Icons.Outlined.FileUpload,
                        title = "Export Tasks",
                        subtitle = "Save your tasks to a backup file",
                        onClick = onNavigateToExport
                    )
                    HorizontalDivider(color = Color(0xFFF1F5F9), thickness = 1.dp)
                    SettingsClickableRow(
                        icon = Icons.Outlined.FileDownload,
                        title = "Import Tasks",
                        subtitle = "Import tasks from a backup file",
                        onClick = onNavigateToRestore
                    )
                }
            }

            // ── Section 4: About ──────────────────────────────────────────────
            SettingsSectionHeader(title = "About", modifier = Modifier.padding(top = 20.dp))
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                border = BorderStroke(1.dp, Color(0xFFD8D7E8)),
                elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 20.dp, horizontal = 16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Surface(
                        shape = RoundedCornerShape(14.dp),
                        color = Color(0xFFE0E0FF),
                        modifier = Modifier.size(44.dp)
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Icon(
                                imageVector = Icons.Filled.CheckCircle,
                                contentDescription = "TaskFlow",
                                tint = TaskFlowPrimary,
                                modifier = Modifier.size(24.dp)
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(10.dp))

                    Text(
                        text = "TaskFlow",
                        fontSize = 16.sp,
                        fontWeight = FontWeight.Normal,
                        color = Color(0xFF111827)
                    )

                    Spacer(modifier = Modifier.height(4.dp))

                    Text(
                        text = "Version 1.0",
                        fontSize = 11.sp,
                        color = Color(0xFF6B7280)
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    Text(
                        text = "Privacy Policy & Terms of Service",
                        fontSize = 10.sp,
                        color = TaskFlowPrimary,
                        fontWeight = FontWeight.Normal,
                        modifier = Modifier.clickable {
                            featureNoticeMessage = "TaskFlow Privacy Policy & Terms of Service (Version 1.0)."
                        }
                    )
                }
            }

            SettingsSectionHeader(title = "Account", modifier = Modifier.padding(top = 20.dp))
            // Account details follow the wireframe sections. ─────────────────────────
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 12.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                // Avatar circle with Initials
                Surface(
                    shape = CircleShape,
                    color = Color(0xFFE0EAFF),
                    modifier = Modifier.size(76.dp)
                ) {
                    Box(contentAlignment = Alignment.Center) {
                        Text(
                            text = initials,
                            fontSize = 26.sp,
                            fontWeight = FontWeight.ExtraBold,
                            color = Color(0xFF1D4ED8)
                        )
                    }
                }

                Spacer(modifier = Modifier.height(12.dp))

                // Display Name
                Text(
                    text = resolvedName,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF111827)
                )

                Spacer(modifier = Modifier.height(3.dp))

                // Email
                Text(
                    text = resolvedEmail,
                    fontSize = 13.5.sp,
                    color = Color(0xFF6B7280)
                )

                Spacer(modifier = Modifier.height(10.dp))

                // Linked Account Badge Pill
                if (currentUser == null) {
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = Color(0xFFF3F4F6),
                        border = BorderStroke(1.dp, Color(0xFFE5E7EB))
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "•",
                                color = Color(0xFF6B7280),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = "Guest Mode",
                                color = Color(0xFF4B5563),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }
                } else if (isGoogleAccount) {
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = Color(0xFFECFDF5),
                        border = BorderStroke(1.dp, Color(0xFFA7F3D0))
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "✓",
                                color = Color(0xFF047857),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = "Connected with Google",
                                color = Color(0xFF047857),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }
                } else {
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = Color(0xFFEEF2FF),
                        border = BorderStroke(1.dp, Color(0xFFC7D2FE))
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "✓",
                                color = Color(0xFF4338CA),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = "Signed in with Email",
                                color = Color(0xFF4338CA),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }
                }
            }

            // ── Section 5: Log out Button (After About) ───────────────────────
            Surface(
                onClick = { showLogoutDialog = true },
                shape = RoundedCornerShape(16.dp),
                color = Color.White,
                border = BorderStroke(1.dp, Color(0xFFFEE2E2)),
                shadowElevation = 1.dp,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(54.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxSize(),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.AutoMirrored.Outlined.Logout,
                        contentDescription = "Log out",
                        tint = Color(0xFFDC2626),
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "Log out",
                        fontSize = 16.sp,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFFDC2626)
                    )
                }
            }

            Spacer(modifier = Modifier.height(24.dp))
        }
    }
}

@Composable
private fun SettingsSectionHeader(title: String, modifier: Modifier = Modifier) {
    Text(
        text = title,
        fontSize = 16.sp,
        fontWeight = FontWeight.Normal,
        color = Color(0xFF111827),
        modifier = modifier
    )
}

@Composable
private fun SettingsSwitchRow(
    icon: ImageVector,
    title: String,
    subtitle: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
    iconTint: Color = Color(0xFF4B5563)
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 72.dp)
            .toggleable(value = checked, role = Role.Switch, onValueChange = onCheckedChange)
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            tint = iconTint,
            modifier = Modifier.size(20.dp)
        )
        Spacer(modifier = Modifier.width(16.dp))
        Column(modifier = Modifier.weight(1f).padding(end = 12.dp)) {
            Text(
                text = title,
                fontSize = 13.sp,
                fontWeight = FontWeight.Normal,
                color = Color(0xFF1F2937)
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = subtitle,
                fontSize = 10.sp,
                lineHeight = 15.sp,
                color = Color(0xFF6B7280)
            )
        }
        SettingsSwitch(checked)
    }
}

/** The whole row is the accessible switch; this canvas only draws its compact visual. */
@Composable
private fun SettingsSwitch(checked: Boolean) {
    val progress by animateFloatAsState(if (checked) 1f else 0f, label = "Settings switch")
    Canvas(modifier = Modifier.size(width = 36.dp, height = 24.dp)) {
        val radius = 10.dp.toPx()
        val trackHeight = 12.dp.toPx()
        drawRoundRect(
            color = if (checked) TaskFlowPrimary.copy(alpha = 0.65f) else Color(0xFF8B8B97),
            topLeft = Offset(0f, (size.height - trackHeight) / 2),
            size = Size(size.width, trackHeight),
            cornerRadius = CornerRadius(trackHeight / 2)
        )
        drawCircle(
            color = if (checked) TaskFlowPrimary else Color(0xFF202124),
            radius = radius,
            center = Offset(radius + (size.width - 2 * radius) * progress, size.height / 2)
        )
    }
}

@Composable
private fun SettingsClickableRow(
    icon: ImageVector,
    title: String,
    subtitle: String,
    onClick: () -> Unit,
    enabled: Boolean = true,
    iconTint: Color = if (enabled) Color(0xFF4B5563) else Color(0xFFCBD5E1)
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 72.dp)
            .clickable(enabled = enabled, onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            tint = iconTint,
            modifier = Modifier.size(20.dp)
        )
        Spacer(modifier = Modifier.width(16.dp))
        Column(modifier = Modifier.weight(1f).padding(end = 12.dp)) {
            Text(
                text = title,
                fontSize = 13.sp,
                fontWeight = FontWeight.Normal,
                color = if (enabled) Color(0xFF1F2937) else Color(0xFF94A3B8)
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = subtitle,
                fontSize = 10.sp,
                lineHeight = 15.sp,
                color = if (enabled) Color(0xFF6B7280) else Color(0xFF94A3B8)
            )
        }
        Icon(
            imageVector = Icons.AutoMirrored.Filled.KeyboardArrowRight,
            contentDescription = null,
            tint = if (enabled) Color(0xFF9CA3AF) else Color(0xFFE2E8F0),
            modifier = Modifier.size(20.dp)
        )
    }
}

private fun getInitials(name: String, email: String): String {
    val cleanName = name.trim()
    if (cleanName.isNotBlank()) {
        val parts = cleanName.split(" ").filter { it.isNotBlank() }
        if (parts.size >= 2) {
            return "${parts.first().first().uppercaseChar()}${parts.last().first().uppercaseChar()}"
        } else if (cleanName.length >= 2) {
            return cleanName.take(2).uppercase()
        } else {
            return cleanName.uppercase()
        }
    }
    val cleanEmail = email.substringBefore('@').trim()
    if (cleanEmail.length >= 2) {
        val parts = cleanEmail.split('.', '_', '-').filter { it.isNotBlank() }
        if (parts.size >= 2) {
            return "${parts.first().first().uppercaseChar()}${parts.last().first().uppercaseChar()}"
        }
        return cleanEmail.take(2).uppercase()
    }
    return "TF"
}

#!/usr/bin/env python3
"""Prepare a pinned QuickBuds Android checkout as an AirBuds 7-only build."""
import json, re, sys
from pathlib import Path

MODEL_ID = "064812"
APP_ID = "com.liveshine.airbuds7"
APP_REPO = "https://github.com/liveshine/Buds"
RELEASES_API = "https://api.github.com/repos/liveshine/Buds/releases?per_page=100"

def read(root, rel):
    p = root / rel
    if not p.is_file():
        raise RuntimeError(f"Missing upstream file: {rel}")
    return p.read_text(encoding="utf-8")

def replace_once(root, rel, old, new):
    s = read(root, rel)
    if s.count(old) != 1:
        raise RuntimeError(f"{rel}: expected exactly one occurrence of {old!r}")
    (root / rel).write_text(s.replace(old, new), encoding="utf-8")

def set_string(root, name, value):
    p = root / "app/src/main/res/values/strings.xml"
    s = p.read_text(encoding="utf-8")
    rx = re.compile(r'(<string name="' + re.escape(name) + r'"[^>]*>).*?(</string>)', re.S)
    s, n = rx.subn(lambda m: m.group(1) + value + m.group(2), s, count=1)
    if n != 1:
        raise RuntimeError(f"Missing string resource: {name}")
    p.write_text(s, encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: prepare.py /path/to/QuickBuds")
    root = Path(sys.argv[1]).resolve()

    # The product ID is the guardrail: the Pro model (064C12) and all other buds are excluded.
    model_path = root / "app/src/main/assets/models.json"
    catalog = json.loads(model_path.read_text(encoding="utf-8"))
    matches = [m for m in catalog.get("whiteList", []) if m.get("id") == MODEL_ID]
    if len(matches) != 1 or matches[0].get("name") != "realme Buds Air7":
        raise RuntimeError("Expected the realme Buds Air7 profile with ID 064812")
    air7 = dict(matches[0])
    air7["confirmed"] = [f for f in air7.get("confirmed", []) if f != "golden"]
    air7["noHearing"] = 1
    catalog["whiteList"], catalog["soundcore"] = [air7], []
    model_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Restrict discovery/setup pairing to the Air7 model name too. The generic upstream
    # driver accepts the whole OPPO/realme UUID family; this app must not auto-connect
    # to a different model just because it shares that protocol.
    device_rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsDevice.kt"
    device_source = read(root, device_rel)
    old_detection = """    fun isBuds(context: Context, device: BluetoothDevice): Boolean = runCatching {
        val uuids = device.uuids?.map { it.uuid.toString() }.orEmpty()
        when (Brand.detect(uuids, device.name)) {
            Brand.OPPO -> true
            Brand.SOUNDCORE -> soundcoreModel(context, device.name)
            null -> ModelCatalog.all(context).any { it.name == device.name }
        }
    }.getOrDefault(false)"""
    new_detection = """    fun isBuds(context: Context, device: BluetoothDevice): Boolean = runCatching {
        // Bluetooth names may add spaces, punctuation or a suffix depending on Android/OEM.
        // Compare a normalized Air7 profile name so the bonded device isn't discarded.
        val name = device.name?.lowercase()?.filter { it.isLetterOrDigit() }.orEmpty()
        ModelCatalog.all(context).any { model ->
            val expected = model.name.lowercase().filter { it.isLetterOrDigit() }
            name.startsWith(expected) ||
                (name.contains("realme") && name.contains("buds") && name.contains("air7"))
        } || prefs(context).getString(KEY_ADDRESS, null) == device.address
    }.getOrDefault(false)"""
    if device_source.count(old_detection) != 1:
        raise RuntimeError("Could not find the upstream paired-device discovery function")
    device_source = device_source.replace(old_detection, new_detection)
    (root / device_rel).write_text(device_source, encoding="utf-8")

    # Distinct package, app version, and display name.
    g = read(root, "app/build.gradle.kts")
    old = "defaultConfig {\n        minSdk = 26"
    new = f'defaultConfig {{\n        applicationId = "{APP_ID}"\n        minSdk = 26'
    if g.count(old) != 1:
        raise RuntimeError("Could not insert the dedicated applicationId")
    g = g.replace(old, new)
    old = 'versionName = "7.1.1"\n        versionCode = versionCodeOf(versionName!!)'
    new = 'versionName = "1.0." + (System.getenv("GITHUB_RUN_NUMBER") ?: "1")\n        versionCode = 900000000 + (System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull() ?: 1)'
    if g.count(old) != 1:
        raise RuntimeError("Could not set the AirBuds version")
    (root / "app/build.gradle.kts").write_text(g.replace(old, new), encoding="utf-8")
    replace_once(root, "settings.gradle.kts",
                 'rootProject.name = "QuickBuds"',
                 'rootProject.name = "Airbuds"')

    # Hide empty model groups in the manual picker.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ModelActivity.kt"
    replace_once(root, rel,
        '            val list = models.filter { it.name.startsWith("$brand ") }.sortedBy { it.name.lowercase() }\n            val body = SettingRowFactory.splitList(this)',
        '            val list = models.filter { it.name.startsWith("$brand ") }.sortedBy { it.name.lowercase() }\n'
        '            if (list.isEmpty()) continue\n            val body = SettingRowFactory.splitList(this)')
    s = read(root, rel)
    start = s.index("        val scModels = ModelCatalog.soundcore(this).sortedBy { it.second.lowercase() }")
    end = s.index("        root.addView(brands)", start)
    block = s[start:end]
    wrapped = ("        // This build intentionally ships without Soundcore profiles.\n"
               "        if (ModelCatalog.soundcore(this).isNotEmpty()) {\n" +
               "".join(("    " + line) if line.strip() else line for line in block.splitlines(keepends=True)) +
               "        }\n")
    (root / rel).write_text(s[:start] + wrapped + s[end:], encoding="utf-8")

    # Remove QuickBuds analytics/install-count pings completely while keeping pure test helpers compiling.
    usage_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/UsagePing.kt"
    usage_s = read(root, usage_rel)
    usage_s = usage_s.replace('    private const val URL_PING = "https://quickbuds-report.spizganed.workers.dev/ping"\n', "")
    usage_s = usage_s.replace(
        "    fun takeReply(c: Context): String? {\n"
        "        val prefs = c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE)\n"
        "        return prefs.getString(KEY_REPLY, null)?.also { prefs.edit().remove(KEY_REPLY).apply() }\n"
        "    }",
        "    @Suppress(\"UNUSED_PARAMETER\")\n    fun takeReply(c: Context): String? = null",
    )
    u_start = usage_s.index("    fun send(c: Context) {")
    usage_s = usage_s[:u_start] + "    @Suppress(\"UNUSED_PARAMETER\")\n    fun send(c: Context) = Unit\n}\n"
    (root / usage_rel).write_text(usage_s, encoding="utf-8")

    # Remove external Ko-fi/Discord prompts and QuickBuds issue-capture dialogs.
    (root / "app/src/main/kotlin/com/spizganed/quickbuds/ui/SupportAsk.kt").write_text('''package com.spizganed.quickbuds.ui

import android.app.Activity
import android.content.Context

@Suppress("UNUSED_PARAMETER")
object SupportAsk {
    enum class Card { GITHUB, KOFI, DISCORD }

    fun pick(
        installedAt: Long, connections: Int, now: Long,
        lastDay: Long, next: (Card) -> Long, off: (Card) -> Boolean
    ): Card? = null

    fun countConnection(c: Context, durationMs: Long) = Unit

    fun maybeShow(activity: Activity) = Unit
}
''', encoding="utf-8")
    (root / "app/src/main/kotlin/com/spizganed/quickbuds/ui/CaptureAsk.kt").write_text('''package com.spizganed.quickbuds.ui

import android.app.Activity

@Suppress("UNUSED_PARAMETER")
object CaptureAsk {
    const val ISSUE_URL = "https://github.com/liveshine/Buds/issues"
    fun show(activity: Activity, onDone: () -> Unit = {}) = onDone()
}
''', encoding="utf-8")

    # Keep ProblemReport scrubbing utilities for local crash/export reading, but remove QuickBuds worker upload & branding.
    prob_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ProblemReport.kt"
    prob_s = read(root, prob_rel)
    prob_s = prob_s.replace('    private const val WORKER = "https://quickbuds-report.spizganed.workers.dev/report"\n', "")
    prob_s = prob_s.replace('"QuickBuds ${UpdateChecker.installed(c)}', '"AirBuds 7 Control ${UpdateChecker.installed(c)}')
    p_start = prob_s.index("    fun send(c: Context, r: Report): Pair<Boolean, String?> {")
    prob_s = prob_s[:p_start] + "    @Suppress(\"UNUSED_PARAMETER\")\n    fun send(c: Context, r: Report): Pair<Boolean, String?> = false to null\n}\n"
    (root / prob_rel).write_text(prob_s, encoding="utf-8")

    # The updater recognises only this app's namespaced release tags and assets; beta channel is disabled.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/UpdateChecker.kt"
    s = read(root, rel)
    s = s.replace('    private const val API = "https://quickbuds-report.spizganed.workers.dev/latest"\n', "")
    old = '    private const val GITHUB = "https://api.github.com/repos/spizganed/QuickBuds/releases?per_page=30"'
    if s.count(old) != 1:
        raise RuntimeError("Could not find upstream update URL")
    s = s.replace(old, f'    private const val GITHUB = "{RELEASES_API}"')
    s = s.replace('private const val CHANNEL_ID = "QuickBuds_Update"',
                  'private const val CHANNEL_ID = "AirBuds7_Update"')
    s = s.replace(
        "    fun setBeta(c: Context, on: Boolean) {\n"
        "        c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE).edit()\n"
        "            .putBoolean(KEY_BETA, on).putLong(KEY_LAST_CHECK, 0L).apply()\n"
        "        PacketLogger.log(\"UPDATE: beta=$on\")\n"
        "    }",
        "    @Suppress(\"UNUSED_PARAMETER\")\n    fun setBeta(c: Context, on: Boolean) = Unit"
    )
    s = s.replace(
        "    fun beta(c: Context): Boolean =\n"
        "        c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE).getBoolean(KEY_BETA, isBeta(installed(c)))",
        "    @Suppress(\"UNUSED_PARAMETER\")\n    fun beta(c: Context): Boolean = false"
    )
    (root / rel).write_text(s, encoding="utf-8")
    replace_once(root, rel,
                 "data class Release(val tag: String, val apkUrl: String?, val notes: String)",
                 "data class Release(val tag: String, val apkUrl: String?, val notes: String, val sha256: String? = null)")
    s = read(root, rel)
    a, b = s.index("    fun fetch(beta: Boolean): Release {"), s.index("    /** The highest Android release", s.index("    fun fetch(beta: Boolean): Release {"))
    s = s[:a] + '''    fun fetch(beta: Boolean): Release {
        val releases = JSONArray(get(GITHUB, "application/vnd.github+json"))
        return pick(releases, beta) ?: throw IllegalStateException("No AirBuds 7 Android release")
    }

''' + s[b:]
    s = s.replace("private const val KEY_ANNOUNCED =", "const val KEY_ANNOUNCED =")
    s = s.replace("private const val KEY_DIALOG_SHOWN =", "const val KEY_DIALOG_SHOWN =")
    a = s.index("    private fun release(json: JSONObject, beta: Boolean): Release? {")
    b = s.index("    /** True when [remote]", a)
    replacement = r"""    @Suppress("UNUSED_PARAMETER")
    private fun release(json: JSONObject, beta: Boolean): Release? {
        val releaseName = json.optString("name")
        val rawTag = json.optString("tag_name")
        if (!releaseName.startsWith("AirBuds 7 Control ") ||
            !rawTag.startsWith("airbuds7-v") || json.optBoolean("draft") ||
            json.optBoolean("prerelease")) return null
        val tag = rawTag.removePrefix("airbuds7-")
        val body = json.optString("body").takeIf { it != "null" }.orEmpty()
        val selectedAbi = when {
            Build.SUPPORTED_ABIS.contains("arm64-v8a") -> "arm64-v8a"
            Build.SUPPORTED_ABIS.contains("armeabi-v7a") -> "armeabi-v7a"
            else -> return null
        }
        val checksumKey = if (selectedAbi == "arm64-v8a") "SHA256_ARM64" else "SHA256_ARMV7"
        val sha = Regex("(?m)^$checksumKey=([A-Fa-f0-9]{64})\\s*$").find(body)
            ?.groupValues?.getOrNull(1)?.lowercase() ?: return null
        val assets = json.optJSONArray("assets") ?: return null
        val suffix = "-$selectedAbi.apk"
        val apk = (0 until assets.length())
            .map { assets.getJSONObject(it).optString("browser_download_url") }
            .firstOrNull { it.endsWith(suffix, ignoreCase = true) }
            ?: return null
        return Release(tag, apk, body, sha)
    }

"""
    s = s[:a] + replacement + s[b:]
    update_helpers = '''    fun archivePackageName(context: Context, apk: File): String? = runCatching {
        context.packageManager.getPackageArchiveInfo(apk.absolutePath, 0)?.packageName
    }.getOrNull()

    fun verifySha256(file: File, expected: String): Boolean = runCatching {
        val digest = java.security.MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(8192)
            while (true) {
                val count = input.read(buffer)
                if (count <= 0) break
                digest.update(buffer, 0, count)
            }
        }
        digest.digest().joinToString("") { "%02x".format(it) }.equals(expected, ignoreCase = true)
    }.getOrDefault(false)

'''
    insert_at = "    /** On a cold start the last update's download (UpdateActivity, ~2.5 MB) is installed or abandoned: delete it. */"
    if s.count(insert_at) != 1:
        raise RuntimeError("Could not insert the AirBuds package/checksum helpers")
    s = s.replace(insert_at, update_helpers + insert_at)
    s = s.replace('"quickbuds-update.apk"', '"airbuds7-update.apk"')
    (root / rel).write_text(s, encoding="utf-8")

    # The downloaded APK must match the advertised checksum and package ID.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/UpdateActivity.kt"
    s = read(root, rel)
    s = s.replace('val out = File(cacheDir, "quickbuds-update.apk")',
                  'val out = File(cacheDir, "airbuds7-update.apk")')
    old_download = '''                UpdateChecker.download(url, out) { pct ->
                    handler.post {
                        if (pct < 0) return@post
                        progress.isIndeterminate = false
                        progress.progress = pct
                        statusText.text = getString(R.string.update_downloading, pct)
                    }
                }'''
    new_download = old_download + '''
                val expectedSha = release?.sha256
                    ?: throw IllegalStateException("The release has no SHA-256 checksum.")
                if (!UpdateChecker.verifySha256(out, expectedSha)) {
                    out.delete()
                    throw IllegalStateException("Update checksum mismatch. Download cancelled.")
                }'''
    if s.count(old_download) != 1:
        raise RuntimeError("Could not add the downloaded APK checksum check")
    s = s.replace(old_download, new_download)
    install_marker = '''        if (!packageManager.canRequestPackageInstalls()) {'''
    install_check = '''        if (UpdateChecker.archivePackageName(this, apk) != packageName) {
            statusText.text = getString(R.string.update_failed, "APK is not an AirBuds 7 Control package")
            return
        }
'''
    if s.count(install_marker) != 1:
        raise RuntimeError("Could not add the APK signing check")
    s = s.replace(install_marker, install_check + install_marker)
    (root / rel).write_text(s, encoding="utf-8")

    # Rebrand translated UI resources. Keep original Kotlin packages/JNI names for compatibility.
    for p in (root / "app/src/main/res").glob("values*/strings.xml"):
        p.write_text(p.read_text(encoding="utf-8").replace("QuickBuds", "AirBuds 7"), encoding="utf-8")
    set_string(root, "app_name", "Airbuds")
    set_string(root, "default_device_name", "realme Buds Air7")
    set_string(root, "about_tagline", "Control realme Buds Air7 directly over Bluetooth. No Realme Link app needed.")
    set_string(root, "about_privacy_body",
        "AirBuds 7 Control runs locally on your device using Bluetooth. No install counts, usage analytics, or crash "
        "telemetry are sent. Only optional update checks query GitHub releases for new versions.")
    set_string(root, "about_privacy_reply", "")
    set_string(root, "settings_privacy_sub", "Local Bluetooth privacy &amp; updates")
    set_string(root, "settings_about_sub", "Version, GitHub, updates")
    set_string(root, "crash_title", "AirBuds 7 closed unexpectedly")
    set_string(root, "crash_saved_to",
        "Saved to:\nDownload/AirBuds7/\n\nThis message appears once. Share it if you want to save a copy.")
    set_string(root, "settings_background_title", "Keep background service active")
    set_string(root, "settings_background_sub",
        "Off by default: syncs battery on connect, shows notification, then shuts down automatically.")
    set_string(root, "settings_background_warn_title", "Turn off background service?")
    set_string(root, "settings_background_warn_body",
        "Audio keeps playing. Battery syncs automatically on connect and shuts down right after to save power.")
    set_string(root, "problem_unsupported",
        "AirBuds 7 Control is made only for realme Buds Air7. Connect the supported model.")

    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/AboutActivity.kt"
    s = read(root, rel)
    s = s.replace('const val GITHUB_URL = "https://github.com/spizganed/QuickBuds"',
                  f'const val GITHUB_URL = "{APP_REPO}"')
    s = s.replace('val KOFI_URL: String? = "https://ko-fi.com/spizganed"',
                  "val KOFI_URL: String? = null")
    (root / rel).write_text(s, encoding="utf-8")

    rel = "app/src/main/kotlin/com/spizganed/quickbuds/QuickBudsApp.kt"
    s = read(root, rel)
    s = s.replace('const val PUBLIC_DIR = "QuickBuds"', 'const val PUBLIC_DIR = "AirBuds7"')
    s = s.replace('QuickBuds crash report', 'AirBuds 7 Control crash report')
    (root / rel).write_text(s, encoding="utf-8")

    print("Prepared AirBuds 7-only app: realme Buds Air7 / 064812")
    print("Other earbud profiles excluded; telemetry, Ko-fi, Discord & beta channels removed.")

if __name__ == "__main__":
    main()

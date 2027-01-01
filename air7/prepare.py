#!/usr/bin/env python3
"""Prepare a pinned QuickBuds Android checkout as an AirBuds 7-only build."""
import json, re, sys
from pathlib import Path

MODEL_ID = "064812"
APP_ID = "com.liveshine.airbuds7"
APP_REPO = "https://github.com/liveshine/Buds/tree/airbuds7-control"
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
    catalog["whiteList"], catalog["soundcore"] = matches, []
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
        val uuids = device.uuids?.map { it.uuid.toString() }.orEmpty()
        Brand.detect(uuids, device.name) == Brand.OPPO ||
            ModelCatalog.all(context).any { it.name.equals(device.name, ignoreCase = true) }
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
                 'rootProject.name = "AirBuds 7 Control"')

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

    # Telemetry stays opt-in; automatic app updates are enabled by default.
    replace_once(root, "app/src/main/kotlin/com/spizganed/quickbuds/ui/UsagePing.kt",
                 "if (!prefs.getBoolean(KEY_ENABLED, true)) return",
                 "if (!prefs.getBoolean(KEY_ENABLED, false)) return")
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/PrivacyActivity.kt"
    s = read(root, rel).replace("prefs.getBoolean(UsagePing.KEY_ENABLED, true)",
                                "prefs.getBoolean(UsagePing.KEY_ENABLED, false)")
    # Preserve the updater's default-on preference; users can disable it in Privacy & updates.
    (root / rel).write_text(s, encoding="utf-8")

    # The updater recognises only this app's namespaced release tags and assets.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/UpdateChecker.kt"
    s = read(root, rel)
    s = s.replace('    private const val API = "https://quickbuds-report.spizganed.workers.dev/latest"\n', "")
    old = '    private const val GITHUB = "https://api.github.com/repos/spizganed/QuickBuds/releases?per_page=30"'
    if s.count(old) != 1:
        raise RuntimeError("Could not find upstream update URL")
    s = s.replace(old, f'    private const val GITHUB = "{RELEASES_API}"')
    s = s.replace("    /** Settings › App › Check for updates (default on). */",
                  "    /** Settings › App › Check for updates (default on). */")
    s = s.replace('private const val CHANNEL_ID = "QuickBuds_Update"',
                  'private const val CHANNEL_ID = "AirBuds7_Update"')
    # The AirBuds updater is enabled by default, like the upstream updater.
    # Replace upstream/Worker checks with Buds releases only.
    # Carry the release checksum with the matching APK so downloaded bytes can be verified.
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
    replacement = r"""    private fun release(json: JSONObject, beta: Boolean): Release? {
        val releaseName = json.optString("name")
        val rawTag = json.optString("tag_name")
        if (!releaseName.startsWith("AirBuds 7 Control ") ||
            !rawTag.startsWith("airbuds7-v") || json.optBoolean("draft")) return null
        if (json.optBoolean("prerelease") && !beta) return null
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
    # The previous replacement block re-reads UpdateChecker.kt after changing it. Re-apply
    # all app-specific release settings to the final in-memory source before writing it.
    old_url = '    private const val GITHUB = "https://api.github.com/repos/spizganed/QuickBuds/releases?per_page=30"'
    if s.count(old_url) != 1:
        raise RuntimeError("Could not replace the final upstream release URL")
    s = s.replace(old_url, f'    private const val GITHUB = "{RELEASES_API}"')
    s = s.replace('    private const val API = "https://quickbuds-report.spizganed.workers.dev/latest"\\n', "")
    s = s.replace('private const val CHANNEL_ID = "QuickBuds_Update"',
                  'private const val CHANNEL_ID = "AirBuds7_Update"')
    # Verify release payload integrity and ensure an update is signed for this exact package.
    signature_helpers = '''    /**
     * Returns hashes of the certificates that signed this exact APK. Use apkContentsSigners
     * for both installed and archived packages: signingCertificateHistory can contain an
     * older upload key after rotation and is not the identity of the APK being installed.
     */
    @Suppress("DEPRECATION")
    private fun signerSha256(info: android.content.pm.PackageInfo?): Set<String> {
        if (info == null) return emptySet()
        val signers = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            info.signingInfo?.apkContentsSigners
        } else {
            info.signatures
        }
        return signers.orEmpty().map { signature ->
            val digest = java.security.MessageDigest.getInstance("SHA-256")
                .digest(signature.toByteArray())
            digest.joinToString("") { "%02x".format(it) }
        }.toSet()
    }

    @Suppress("DEPRECATION")
    private fun signingFlags(): Int = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P)
        android.content.pm.PackageManager.GET_SIGNING_CERTIFICATES
    else android.content.pm.PackageManager.GET_SIGNATURES

    fun installedSigningSha256(context: Context): Set<String> = runCatching {
        signerSha256(context.packageManager.getPackageInfo(context.packageName, signingFlags()))
    }.getOrDefault(emptySet())

    fun archiveSigningSha256(context: Context, apk: File): Set<String> = runCatching {
        signerSha256(context.packageManager.getPackageArchiveInfo(apk.absolutePath, signingFlags()))
    }.getOrDefault(emptySet())

    fun archivePackageName(context: Context, apk: File): String? = runCatching {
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
        raise RuntimeError("Could not insert AirBuds update verification helpers")
    s = s.replace(insert_at, signature_helpers + insert_at)
    s = s.replace('"quickbuds-update.apk"', '"airbuds7-update.apk"')
    (root / rel).write_text(s, encoding="utf-8")

    # The downloaded APK must match the advertised checksum, package ID and currently installed signer.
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
        val installedSigners = UpdateChecker.installedSigningSha256(this)
        val incomingSigners = UpdateChecker.archiveSigningSha256(this, apk)
        if (installedSigners.isEmpty() || incomingSigners.isEmpty() ||
            installedSigners != incomingSigners) {
            statusText.text = getString(R.string.update_failed, "APK signing key does not match this installation")
            return
        }
'''
    if s.count(install_marker) != 1:
        raise RuntimeError("Could not add the APK signing check")
    s = s.replace(install_marker, install_check + install_marker)
    (root / rel).write_text(s, encoding="utf-8")

    (root / rel).write_text(s, encoding="utf-8")

    # Rebrand translated UI resources. Keep original Kotlin packages/JNI names for compatibility.
    for p in (root / "app/src/main/res").glob("values*/strings.xml"):
        p.write_text(p.read_text(encoding="utf-8").replace("QuickBuds", "AirBuds 7"), encoding="utf-8")
    set_string(root, "app_name", "AirBuds 7 Control")
    set_string(root, "default_device_name", "realme Buds Air7")
    set_string(root, "about_tagline", "Control realme Buds Air7 directly over Bluetooth. No Realme Link app needed.")
    set_string(root, "about_license_body",
        "AirBuds 7 Control is based on QuickBuds and is licensed under the GNU General Public License v3.0 or later. "
        "Original copyright notices and credits are retained. The source code and attribution are available on GitHub.")
    set_string(root, "about_privacy_body",
        "Install-count telemetry is off by default. If enabled, AirBuds 7 Control sends the app version and a random "
        "install ID to the upstream QuickBuds project; it sends no earbud data. A diagnostic report is sent to that "
        "project only when you choose Send.")
    set_string(root, "settings_ping_sub",
        "Optional install count sent to the upstream QuickBuds project; off by default")
    set_string(root, "about_discord", "QuickBuds community")
    set_string(root, "about_discord_desc", "Join the upstream QuickBuds community on Discord")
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
    s = read(root, rel).replace('const val PUBLIC_DIR = "QuickBuds"',
                                'const val PUBLIC_DIR = "AirBuds7"')
    (root / rel).write_text(s, encoding="utf-8")

    print("Prepared AirBuds 7-only app: realme Buds Air7 / 064812")
    print("Other earbud profiles excluded; Android controls, tests, widgets, tiles and notifications retained.")
    print("Telemetry defaults to off; Buds-only automatic update checks are enabled.")

if __name__ == "__main__":
    main()

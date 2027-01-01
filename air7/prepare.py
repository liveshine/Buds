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
        val saved = prefs(context).getString(KEY_ADDRESS, null)
        device.address == saved || isAir7Name(device.name)
    }.getOrDefault(false)

    /** Air7 names may have a random suffix added by Android / the Bluetooth stack. */
    private fun isAir7Name(name: String?): Boolean {
        val normalized = name.orEmpty().lowercase().filter { it.isLetterOrDigit() }
        val expected = ModelCatalog.allForAir7Name()
        return normalized.startsWith(expected) && !normalized.contains("pro")
    }"""
    if device_source.count(old_detection) != 1:
        raise RuntimeError("Could not find the upstream paired-device discovery function")
    device_source = device_source.replace(old_detection, new_detection)
    device_source = device_source.replace(
        "import com.spizganed.quickbuds.protocol.Brand\n", ""
    )
    device_source = device_source.replace(
        "picked?.let { name -> bonded.firstOrNull { it.name == name } }?.let { return it.also { d -> remember(context, d) } }",
        "picked?.let { bonded.firstOrNull { isAir7Name(it.name) } }?.let { return it.also { d -> remember(context, d) } }"
    )
    # Keep the model name derived from the one retained catalogue entry, not a hard-coded Bluetooth alias.
    device_source = device_source.replace(
        "    /** Air7 names may have a random suffix added by Android / the Bluetooth stack. */\n"
        "    private fun isAir7Name(name: String?): Boolean {\n"
        "        val normalized = name.orEmpty().lowercase().filter { it.isLetterOrDigit() }\n"
        "        val expected = ModelCatalog.allForAir7Name()\n"
        "        return normalized.startsWith(expected) && !normalized.contains(\"pro\")\n"
        "    }",
        "    /** Air7 names may have a random suffix added by Android / the Bluetooth stack. */\n"
        "    private fun isAir7Name(name: String?): Boolean {\n"
        "        val normalized = name.orEmpty().lowercase().filter { it.isLetterOrDigit() }\n"
        "        val expected = ModelCatalog.all(context = null).firstOrNull()?.name?.lowercase()\n"
        "            ?.filter { it.isLetterOrDigit() } ?: \"realm ebudsair7\".filter { it.isLetterOrDigit() }\n"
        "        return normalized.startsWith(expected) && !normalized.contains(\"pro\")\n"
        "    }"
    )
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

    # Telemetry and auto-updates are opt-in. Keep the privacy switches available.
    replace_once(root, "app/src/main/kotlin/com/spizganed/quickbuds/ui/UsagePing.kt",
                 "if (!prefs.getBoolean(KEY_ENABLED, true)) return",
                 "if (!prefs.getBoolean(KEY_ENABLED, false)) return")
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/PrivacyActivity.kt"
    s = read(root, rel).replace("prefs.getBoolean(UsagePing.KEY_ENABLED, true)",
                                "prefs.getBoolean(UsagePing.KEY_ENABLED, false)")
    s = s.replace("prefs.getBoolean(UpdateChecker.KEY_AUTO, true)",
                  "prefs.getBoolean(UpdateChecker.KEY_AUTO, false)")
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
                  "    /** Settings › App › Check for updates (default off). */")
    s = s.replace('private const val CHANNEL_ID = "QuickBuds_Update"',
                  'private const val CHANNEL_ID = "AirBuds7_Update"')
    s = s.replace("getBoolean(KEY_AUTO, true)", "getBoolean(KEY_AUTO, false)")
    a, b = s.index("    fun fetch(beta: Boolean): Release {"), s.index("    /** The highest Android release", s.index("    fun fetch(beta: Boolean): Release {"))
    s = s[:a] + '''    fun fetch(beta: Boolean): Release {
        val releases = JSONArray(get(GITHUB, "application/vnd.github+json"))
        return pick(releases, beta) ?: throw IllegalStateException("No AirBuds 7 Android release")
    }

''' + s[b:]
    a = s.index("    private fun release(json: JSONObject, beta: Boolean): Release? {")
    b = s.index("    /** True when [remote]", a)
    s = s[:a] + '''    private fun release(json: JSONObject, beta: Boolean): Release? {
        val releaseName = json.optString("name")
        val rawTag = json.optString("tag_name")
        if (!releaseName.startsWith("AirBuds 7 Control ") ||
            !rawTag.startsWith("airbuds7-v") || json.optBoolean("draft")) return null
        if (json.optBoolean("prerelease") && !beta) return null
        val tag = rawTag.removePrefix("airbuds7-")
        val assets = json.optJSONArray("assets") ?: return null
        val apk = (0 until assets.length())
            .map { assets.getJSONObject(it).optString("browser_download_url") }
            .firstOrNull { it.endsWith(".apk", ignoreCase = true) }
            ?: return null
        return Release(tag, apk, json.optString("body").takeIf { it != "null" }.orEmpty())
    }

''' + s[b:]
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
    print("Telemetry and automatic updates default to off.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Prune the pinned QuickBuds checkout to the realme Buds Air7 Android target."""
import re
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: prune.py /path/to/prepared/QuickBuds")
    root = Path(sys.argv[1]).resolve()

    def read(rel: str) -> str:
        path = root / rel
        if not path.is_file():
            raise RuntimeError(f"Missing file while pruning Air7 build: {rel}")
        return path.read_text(encoding="utf-8")

    def write(rel: str, value: str) -> None:
        (root / rel).write_text(value, encoding="utf-8")

    def replace_once(rel: str, old: str, new: str) -> None:
        source = read(rel)
        count = source.count(old)
        if count != 1:
            raise RuntimeError(f"{rel}: expected one target block, found {count}: {old[:80]!r}")
        write(rel, source.replace(old, new))

    def replace_section(rel: str, start: str, end: str, replacement: str) -> None:
        source = read(rel)
        if source.count(start) != 1 or source.count(end) != 1:
            raise RuntimeError(f"{rel}: section markers not unique")
        first = source.index(start)
        last = source.index(end, first)
        if last <= first:
            raise RuntimeError(f"{rel}: section marker order is invalid")
        write(rel, source[:first] + replacement + source[last:])

    # Enable R8 code optimization and unused-resource removal for the installable debug APK too.
    rel = "app/build.gradle.kts"
    gradle = read(rel)
    replace_once(
        rel,
        '    buildTypes {\n        getByName("release") {',
        '''    buildTypes {
        getByName("debug") {
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
        getByName("release") {'''
    )
    gradle = read(rel)
    if gradle.count("            isMinifyEnabled = false\n            isShrinkResources = false") != 1:
        raise RuntimeError("Expected the unshrunk upstream release build type")
    write(rel, gradle.replace(
        "            isMinifyEnabled = false\n            isShrinkResources = false",
        "            isMinifyEnabled = true\n            isShrinkResources = true"
    ))

    rel = "app/proguard-rules.pro"
    rules = read(rel)
    jni_rule = "-keep class com.spizganed.quickbuds.protocol.RustDriver { *; }"
    if jni_rule not in rules:
        write(rel, rules + "\n# JNI exports are resolved by their exact JVM class and method names.\n" + jni_rule + "\n")

    # Remove the unused Soundcore-name helper left behind by the pairing filter.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsDevice.kt"
    device_source = read(rel)
    start = "    /**\\n     * A Soundcore device counts as the buds only with the name of a model the driver knows"
    end = "    fun remember(context: Context, device: BluetoothDevice) {"
    if device_source.count(start) != 1 or device_source.count(end) != 1:
        raise RuntimeError("BudsDevice.kt: Soundcore-only helper markers not found")
    first = device_source.index(start)
    last = device_source.index(end, first)
    device_source = device_source[:first] + device_source[last:]
    write(rel, device_source)

    # This derivative has one supported protocol family: OPPO/realme.
    write("app/src/main/kotlin/com/spizganed/quickbuds/protocol/Brand.kt", '''package com.spizganed.quickbuds.protocol

import android.content.Context

/** The AirBuds 7 build has one supported protocol family: OPPO/realme. */
enum class Brand(val id: String) {
    OPPO("oppo");

    fun services(offered: List<String>): List<String> = RustDriver.services(id, offered)

    companion object {
        @Suppress("UNUSED_PARAMETER")
        fun last(c: Context): Brand = OPPO

        @Suppress("UNUSED_PARAMETER")
        fun setLast(c: Context, brand: Brand) = Unit

        fun detect(offered: List<String>, name: String?): Brand? =
            RustDriver.detect(offered, name ?: "")?.takeIf { it == OPPO.id }?.let { OPPO }
    }
}
''')

    replace_once(
        "app/src/main/kotlin/com/spizganed/quickbuds/protocol/Soundcore.kt",
        "fun active(c: Context): Boolean = Brand.last(c) == Brand.SOUNDCORE",
        '@Suppress("UNUSED_PARAMETER")\n    fun active(c: Context): Boolean = false'
    )

    # The filtered catalogue contains one Air7 profile; remove the separate Soundcore catalogue path.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/protocol/ModelCatalog.kt"
    replace_section(
        rel,
        "    /** The Soundcore models (`soundcore` in models.json):",
        "    /** The high-quality codecs, best first, with the names the UI shows. */",
        '''    /** The connected Air7 model as (id, name), for diagnostics and reports. */
    fun reportModel(context: Context): Pair<String, String>? = current(context)?.let { it.id to it.name }

    /** Model names available to AirBuds 7 diagnostics. */
    fun reportNames(context: Context): List<String> = all(context).map { it.name }

'''
    )
    replace_once(
        rel,
        "fun current(context: Context): Model? = if (Brand.last(context) != Brand.OPPO) null else\n        manual(context)?.let { id -> all(context).firstOrNull { it.id == id } } ?: detected(context)",
        "fun current(context: Context): Model? = manual(context)?.let { id -> all(context).firstOrNull { it.id == id } } ?: detected(context)"
    )

    # Keep the manual model selector, but show only the realme Air7 model section.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ModelActivity.kt"
    model_ui = read(rel).replace("import com.spizganed.quickbuds.protocol.Soundcore\n", "")
    model_ui = model_ui.replace(
        "ModelCatalog.setManual(this, null); Soundcore.setManual(this, null)",
        "ModelCatalog.setManual(this, null)"
    )
    model_ui = model_ui.replace("                    Soundcore.setManual(this, null)\n", "")
    write(rel, model_ui)
    replace_section(
        rel,
        "        for ((brand, label) in listOf(",
        "        root.addView(brands)",
        '''        val list = models.filter { it.name.startsWith("realme ") }.sortedBy { it.name.lowercase() }
        if (list.isNotEmpty()) {
            val body = SettingRowFactory.splitList(this)
            for (m in list) {
                SettingRowFactory.addSplit(body, row(m.id, m.name, m.id.takeIf { nameCount[m.name]!! > 1 }) {
                    ModelCatalog.setManual(this, m.id)
                })
            }
            section(R.string.model_brand_realme, list.map { it.id }.toSet(), body)
        }
'''
    )
    model_ui = read(rel)
    model_ui = model_ui.replace(
        "    /** The picked model: an OPPO, OnePlus or realme id, else a Soundcore id; null for Automatic. */\n    private fun pick(): String? = ModelCatalog.manual(this) ?: Soundcore.manual(this)",
        "    /** The picked realme Buds Air7 profile; null for Automatic. */\n    private fun pick(): String? = ModelCatalog.manual(this)"
    )
    write(rel, model_ui)

    # The home screen links directly to the Air7 controls, not other-brand screens.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    source = read(rel)
    for old, new in [
        ("if (soundcore()) SoundcoreEqActivity::class.java else EqActivity::class.java", "EqActivity::class.java"),
        ("if (soundcore()) SoundcoreDualActivity::class.java else DualDeviceActivity::class.java", "DualDeviceActivity::class.java"),
        ("if (soundcore()) SoundcoreSettingsActivity::class.java else EarbudSettingsActivity::class.java", "EarbudSettingsActivity::class.java"),
    ]:
        if source.count(old) != 1:
            raise RuntimeError(f"{rel}: expected one other-brand screen route")
        source = source.replace(old, new)
    source = source.replace(
        "    /** The current or last link is Soundcore: the rows open the Soundcore screens. */\n"
        "    private fun soundcore() = com.spizganed.quickbuds.protocol.Soundcore.active(this)\n\n",
        ""
    )
    source = source.replace(
        "deviceNameText.text = ModelCatalog.current(this)?.name ?: com.spizganed.quickbuds.protocol.Soundcore.name(this)\n"
        "            ?: getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).getString(ModelCatalog.KEY_DEVICE_NAME, null)",
        "deviceNameText.text = ModelCatalog.current(this)?.name\n"
        "            ?: getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).getString(ModelCatalog.KEY_DEVICE_NAME, null)"
    )
    write(rel, source)

    # Do not register Soundcore-only screens as Android components.
    rel = "app/src/main/AndroidManifest.xml"
    manifest = read(rel)
    for name in ("SoundcoreSettingsActivity", "SoundcoreButtonsActivity", "SoundcoreEqActivity", "SoundcoreDualActivity"):
        pattern = re.compile(
            r'\n\s*<activity(?=[^>]*android:name="\.ui\.' + re.escape(name) + r'")[^>]*/>',
            re.S
        )
        manifest, count = pattern.subn("", manifest, count=1)
        if count != 1:
            raise RuntimeError(f"AndroidManifest.xml: expected one {name} declaration, removed {count}")
    write(rel, manifest)

    # Remove the Soundcore state path from the connection manager; keep the common OPPO service and listeners.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsConnectionManager.kt"
    manager = read(rel).replace("import com.spizganed.quickbuds.protocol.Soundcore\n", "")
    manager = manager.replace(
        "        // The user's Soundcore pick: the driver uses it only for buds whose state names no model.\n"
        '        if (linkBrand == Brand.SOUNDCORE) r.command("model", "id" to Soundcore.manual(context))\n',
        ""
    )
    manager = manager.replace(
        '        if (linkBrand == Brand.SOUNDCORE) { rust?.command("model", "id" to Soundcore.manual(context)); return }\n',
        ""
    )
    start = '        if (changed("sc")) st.optJSONObject("sc")?.takeIf { it.length() > 0 }?.let { sc ->'
    end = "        if (calls.isNotEmpty()) handler.post"
    if manager.count(start) != 1 or manager.count(end) != 1:
        raise RuntimeError("BudsConnectionManager.kt: Soundcore state block markers not found")
    first = manager.index(start)
    last = manager.index(end, first)
    manager = manager[:first] + manager[last:]
    manager = manager.replace(
        '    val soundcore: org.json.JSONObject? get() = rustLast?.optJSONObject("sc")\n'
        '        ?.takeIf { it.length() > 0 && linkBrand == Brand.SOUNDCORE }',
        "    val soundcore: org.json.JSONObject? get() = null"
    )
    write(rel, manager)

    # Soundcore model-name fallbacks are not needed for the Air7 service.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsService.kt"
    service = read(rel).replace("import com.spizganed.quickbuds.protocol.Soundcore\n", "")
    service = service.replace("            ?: Soundcore.name(this)\n", "")
    write(rel, service)

    # Air7 ANC rows come from the OPPO/realme model profile and command replies.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/protocol/AncModes.kt"
    replace_once(
        rel,
        "            // Soundcore: Off, Transparency and plain noise cancelling (one level), as the model has them.\n"
        "            if (Soundcore.active(context)) return parse(JSONArray(Soundcore.ancModes(context)))\n",
        ""
    )

    # Keep only the shared OPPO/realme row rules.
    write("app/src/main/kotlin/com/spizganed/quickbuds/ui/Rows.kt", '''package com.spizganed.quickbuds.ui

import android.content.Context
import com.spizganed.quickbuds.bluetooth.PhoneSpatial
import com.spizganed.quickbuds.protocol.AncModes
import com.spizganed.quickbuds.protocol.Capabilities
import com.spizganed.quickbuds.protocol.ModelCatalog
import com.spizganed.quickbuds.protocol.RowRules

/** The rows supported by realme Buds Air7, for screens, widgets and Quick Settings tiles. */
object Rows {
    fun of(c: Context): Set<String> = RowRules.rows(
        ModelCatalog.current(c)?.json,
        Capabilities.reply(c),
        Capabilities.commands(c),
        AncModes.of(c).slots().takeIf { it.isNotEmpty() },
        PhoneSpatial.supported(c),
        manual = ModelCatalog.manual(c) != null,
        gestures = !GestureModel.of(c).isEmpty,
        firmware = Capabilities.firmware(c),
        eqCustomRead = Capabilities.eqCustomRead(c)
    )
}
''')

    # Keep Air7 equalizer presets and custom curve logic, removing Soundcore-only EQ commands.
    write("app/src/main/kotlin/com/spizganed/quickbuds/widget/EqPresets.kt", '''package com.spizganed.quickbuds.widget

import android.content.Context
import com.spizganed.quickbuds.R
import com.spizganed.quickbuds.bluetooth.BudsConnectionManager
import com.spizganed.quickbuds.protocol.EqSnapshot
import com.spizganed.quickbuds.protocol.ModelCatalog
import com.spizganed.quickbuds.protocol.RowRules
import com.spizganed.quickbuds.ui.EqActivity
import com.spizganed.quickbuds.ui.Rows
import com.spizganed.quickbuds.ui.ThemeRes

/** The realme Buds Air7 equalizer presets for the Equalizer tile and its cycle. */
object EqPresets {
    private fun prefs(c: Context) = c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE)
    private fun snapshot(c: Context) = EqSnapshot.decode(prefs(c).getString(EqSnapshot.KEY, null))

    fun available(c: Context) = RowRules.EQ in Rows.of(c) && all(c).size > 1

    fun all(c: Context): List<Pair<Int, String>> =
        EqActivity.builtInPresets(c).map { it.first to c.getString(it.second) } +
            if (EqActivity.hasCustom(c)) snapshot(c)?.custom.orEmpty().map { it.id to it.name } else emptyList()

    fun current(c: Context): Int? = snapshot(c)?.current

    fun name(c: Context, id: Int?): String? =
        id?.let { all(c).firstOrNull { p -> p.first == id }?.second ?: c.getString(R.string.eq_custom) }

    private fun key(c: Context) = "eqCycleOff_" + ModelCatalog.reportModel(c)?.first.orEmpty()
    private fun off(c: Context) =
        prefs(c).getString(key(c), null)?.split(',')?.mapNotNull { it.toIntOrNull() }.orEmpty().toSet()

    fun cycle(c: Context): List<Int> {
        val ids = all(c).map { it.first }
        val off = off(c)
        return ids.filter { it !in off }.takeIf { it.size >= 2 } ?: ids
    }

    fun setCycle(c: Context, on: Collection<Int>) =
        prefs(c).edit().putString(key(c), all(c).map { it.first }.filter { it !in on }.joinToString(",")).apply()

    fun next(list: List<Int>, current: Int?): Int? =
        if (list.isEmpty()) null else list[(list.indexOf(current) + 1) % list.size]

    fun select(c: Context, m: BudsConnectionManager, id: Int): Boolean {
        val custom = m.eqCustom.firstOrNull { it.id == id }
        when {
            EqActivity.builtInPresets(c).any { it.first == id } -> m.selectBuiltInEq(id)
            custom != null -> m.selectCustomEq(custom)
            else -> return false
        }
        return true
    }
}
''')

    # Keep Air7 report details and privacy scrubbing; remove Soundcore frame parsing.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ProblemReport.kt"
    report = read(rel)
    old = '''        // A Soundcore link has no OPPO product id or firmware value: the saved ones belong to the last OPPO buds.
        val sc = com.spizganed.quickbuds.protocol.Soundcore.state(c)?.takeIf { com.spizganed.quickbuds.protocol.Soundcore.active(c) }
        val id = sc?.optString("model") ?: Capabilities.productId(c) ?: "?"
        val fw = sc?.optJSONArray("firmware")?.let { a -> (0 until a.length()).joinToString("/") { a.getString(it) } }
            ?: Capabilities.firmware(c) ?: "?"
'''
    new = '''        val id = Capabilities.productId(c) ?: "?"
        val fw = Capabilities.firmware(c) ?: "?"
'''
    if report.count(old) != 1:
        raise RuntimeError("ProblemReport.kt: expected Soundcore header path")
    report = report.replace(old, new)
    report = report.replace(
        '        val sc = maxOf(line.indexOf(": 08 EE 00 00 00 "), line.indexOf(": 09 FF 00 00 01 "))\n'
        "        if (sc >= 0) return dropSoundcoreDeviceBytes(line, sc)\n",
        ""
    )
    start = "    /**\n     * A Soundcore frame (SOUNDCORE-PROTOCOL.md section 2:"
    end = "    private val MAC = Regex"
    if report.count(start) != 1 or report.count(end) != 1:
        raise RuntimeError("ProblemReport.kt: Soundcore data-scrubber markers not found")
    first = report.index(start)
    last = report.index(end, first)
    report = report[:first] + report[last:]
    write(rel, report)

    # Compile only the OPPO/realme protocol driver into the Android JNI library.
    rel = "core/src/lib.rs"
    replace_once(rel, "pub mod samsung;\npub mod soundcore;\n", "")

    rel = "core/src/driver.rs"
    driver = read(rel).replace("use crate::samsung::models::{SPP_LEGACY, SPP_NEW};\n", "")
    replacement = '''/// The Android AirBuds build supports only the OPPO/realme protocol family.
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
pub enum Brand { Oppo }

/// The OPPO control services. 079A first: the one Buds 4 answers. 1107 for other models.
pub const OPPO_SERVICES: [u128; 2] = [0x0000079A_D102_11E1_9B23_00025B00A5A5, 0x00001107_D102_11E1_9B23_00025B00A5A5];

/// Plain SPP fallback used by some realme buds (issue #49).
pub const PLAIN_SPP: u128 = 0x00001101_0000_1000_8000_00805F9B34FB;

impl Brand {
    pub const ALL: [Brand; 1] = [Brand::Oppo];

    pub fn driver(self) -> Box<dyn BudsDriver> {
        Box::new(Watched::new(crate::oppo::driver::Driver::new(Default::default())))
    }

    pub fn id(self) -> &'static str { "oppo" }

    pub fn from_id(id: &str) -> Option<Brand> { (id == "oppo").then_some(Brand::Oppo) }

    fn owns(self, uuid: u128) -> bool { OPPO_SERVICES.contains(&uuid) }

    pub fn detect(services: &[u128], _name: &str) -> Option<Brand> {
        Self::ALL.into_iter().find(|brand| services.iter().any(|&uuid| brand.owns(uuid)))
    }

    pub fn services(self, offered: &[u128]) -> Vec<u128> {
        let plain_only = !offered.is_empty() && !offered.iter().any(|uuid| OPPO_SERVICES.contains(uuid));
        OPPO_SERVICES.into_iter().chain(plain_only.then_some(PLAIN_SPP)).collect()
    }
}

'''
    start = "/// The brands that have a driver."
    end = "/// A driver with a silent-link watch:"
    if driver.count(start) != 1 or driver.count(end) != 1:
        raise RuntimeError("core/src/driver.rs: brand-driver section markers not found")
    first = driver.index(start)
    last = driver.index(end, first)
    driver = driver[:first] + replacement + driver[last:]
    write(rel, driver)

    print("Air7 pruning complete: OPPO/realme driver retained; Soundcore/Samsung paths removed from Android runtime build.")
    print("R8 minification/resource shrinking enabled; Rust JNI methods are explicitly kept.")


if __name__ == "__main__":
    main()

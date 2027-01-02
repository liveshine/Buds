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

    # Produce device-specific APKs so each download contains only one native Bluetooth library.
    gradle = read("app/build.gradle.kts")
    gradle_marker = "    // buildConfig is NOT enabled, deliberately."
    if gradle.count(gradle_marker) != 1:
        raise RuntimeError("Could not find the Android Gradle ABI split insertion point")
    split_block = """    splits {
        abi {
            isEnable = true
            reset()
            include("arm64-v8a", "armeabi-v7a")
            isUniversalApk = false
        }
    }

"""
    write("app/build.gradle.kts", gradle.replace(gradle_marker, split_block + gradle_marker))

    rel = "app/proguard-rules.pro"
    rules = read(rel)
    jni_rule = "-keep class com.spizganed.quickbuds.protocol.RustDriver { *; }"
    if jni_rule not in rules:
        write(rel, rules + "\n# JNI exports are resolved by their exact JVM class and method names.\n" + jni_rule + "\n")

    # Remove the unused Soundcore-name helper left behind by the pairing filter.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsDevice.kt"
    device_source = read(rel)
    start = "    /**\n     * A Soundcore device counts as the buds only with the name of a model the driver knows"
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


    # Nothing Buds mobile presentation: retain the existing service, state store and
    # feature rows, but replace the inherited QuickBuds home layout.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ThemeRes.kt"
    theme = read(rel)
    theme = theme.replace(
        'getBoolean(KEY_NOTHING, false)',
        'getBoolean(KEY_NOTHING, true)'
    )
    if 'getBoolean(KEY_NOTHING, true)' not in theme:
        raise RuntimeError("Could not make the Nothing dot-matrix style the default")
    write(rel, theme)

    write("app/src/main/res/drawable/ic_menu_nothing.xml", '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:pathData="M3,6 L21,6 M3,12 L21,12 M3,18 L21,18"
        android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7"
        android:strokeLineCap="square" />
</vector>
''')
    write("app/src/main/res/drawable/nothing_outline_pill.xml", '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FF080808" />
    <stroke android:width="1dp" android:color="#FF393939" />
    <corners android:radius="32dp" />
</shape>
''')
    write("app/src/main/res/drawable/nothing_sheet_bg.xml", '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FF19191B" />
    <corners android:topLeftRadius="28dp" android:topRightRadius="28dp"
        android:bottomLeftRadius="0dp" android:bottomRightRadius="0dp" />
</shape>
''')
    write("app/src/main/res/drawable/nothing_update_card.xml", '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FF151517" />
    <stroke android:width="1dp" android:color="#FF393939" />
    <corners android:radius="20dp" />
</shape>
''')

    write("app/src/main/res/layout/activity_main.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/mainLayout"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="#FF000000">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="54dp"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="12dp"
        android:paddingEnd="12dp">

        <ImageButton
            android:id="@+id/btnModel"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="@android:color/transparent"
            android:contentDescription="@string/model_title"
            android:padding="9dp"
            android:src="@drawable/ic_menu_nothing"
            android:tint="#FFFFFFFF" />

        <TextView
            android:id="@+id/headerTitle"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:gravity="center"
            android:fontFamily="@font/doto"
            android:text="BUDS AIR 7"
            android:textColor="#FFFFFFFF"
            android:textSize="18sp"
            android:textStyle="bold"
            android:letterSpacing="0.07" />

        <ImageButton
            android:id="@+id/btnDevTools"
            android:layout_width="1dp"
            android:layout_height="1dp"
            android:visibility="gone"
            android:contentDescription="@string/action_dev_tools" />

        <ImageButton
            android:id="@+id/btnSettings"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="@android:color/transparent"
            android:contentDescription="@string/action_settings"
            android:padding="9dp"
            android:src="@drawable/ic_settings_cog"
            android:tint="#FFFFFFFF" />
    </LinearLayout>

    <FrameLayout
        android:id="@+id/contentRoot"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1">

        <com.spizganed.quickbuds.ui.FadingScrollView
            android:id="@+id/mainScroll"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:fillViewport="true"
            android:scrollbars="none">

            <LinearLayout
                android:id="@+id/tiles"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical"
                android:paddingStart="20dp"
                android:paddingEnd="20dp"
                android:paddingTop="8dp"
                android:paddingBottom="28dp">

                <LinearLayout
                    android:id="@+id/batteryCard"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:gravity="center_horizontal"
                    android:paddingTop="8dp"
                    android:paddingBottom="12dp">

                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:text="BATTERY"
                        android:fontFamily="@font/doto"
                        android:textColor="#FF777777"
                        android:textSize="11sp"
                        android:letterSpacing="0.12"
                        android:layout_marginBottom="4dp" />

                    <FrameLayout
                        android:id="@+id/statusSlot"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:minHeight="170dp" />

                    <TextView
                        android:id="@+id/deviceNameText"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:gravity="center"
                        android:fontFamily="@font/doto"
                        android:text="@string/default_device_name"
                        android:textColor="#FFAAAAAA"
                        android:textSize="12sp"
                        android:letterSpacing="0.04"
                        android:visibility="invisible"
                        android:layout_marginTop="2dp" />

                    <LinearLayout
                        android:id="@+id/connPill"
                        android:layout_width="wrap_content"
                        android:layout_height="38dp"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/nothing_outline_pill"
                        android:gravity="center"
                        android:orientation="horizontal"
                        android:paddingStart="18dp"
                        android:paddingEnd="18dp"
                        android:clickable="true"
                        android:focusable="true">

                        <ImageView
                            android:id="@+id/connDot"
                            android:layout_width="9dp"
                            android:layout_height="9dp"
                            android:src="@drawable/ic_status_dot_empty"
                            android:contentDescription="@string/conn_status_desc" />

                        <TextView
                            android:id="@+id/connText"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginStart="9dp"
                            android:fontFamily="@font/doto"
                            android:text="@string/conn_off"
                            android:textColor="#FFAAAAAA"
                            android:textSize="12sp" />
                    </LinearLayout>
                </LinearLayout>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="58dp"
                    android:layout_marginTop="10dp"
                    android:orientation="horizontal">

                    <TextView
                        android:id="@+id/btnEqualizer"
                        android:layout_width="0dp"
                        android:layout_height="match_parent"
                        android:layout_weight="1"
                        android:layout_marginEnd="6dp"
                        android:background="@drawable/nothing_outline_pill"
                        android:gravity="center"
                        android:clickable="true"
                        android:focusable="true"
                        android:fontFamily="@font/doto"
                        android:text="EQUALISER"
                        android:textColor="#FFFFFFFF"
                        android:textSize="12sp"
                        android:letterSpacing="0.05" />

                    <TextView
                        android:id="@+id/btnControls"
                        android:layout_width="0dp"
                        android:layout_height="match_parent"
                        android:layout_weight="1"
                        android:layout_marginStart="6dp"
                        android:background="@drawable/nothing_outline_pill"
                        android:gravity="center"
                        android:clickable="true"
                        android:focusable="true"
                        android:fontFamily="@font/doto"
                        android:text="CONTROLS"
                        android:textColor="#FFFFFFFF"
                        android:textSize="12sp"
                        android:letterSpacing="0.05" />
                </LinearLayout>

                <TextView
                    android:id="@+id/btnNoiseControl"
                    android:layout_width="match_parent"
                    android:layout_height="58dp"
                    android:layout_marginTop="12dp"
                    android:background="@drawable/nothing_outline_pill"
                    android:gravity="center"
                    android:clickable="true"
                    android:focusable="true"
                    android:fontFamily="@font/doto"
                    android:text="◉   NOISE CONTROL"
                    android:textColor="#FFFFFFFF"
                    android:textSize="13sp"
                    android:letterSpacing="0.05" />

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="16dp"
                    android:gravity="center"
                    android:fontFamily="@font/doto"
                    android:text="REALME BUDS AIR 7"
                    android:textColor="#FF555555"
                    android:textSize="10sp"
                    android:letterSpacing="0.12" />
            </LinearLayout>
        </com.spizganed.quickbuds.ui.FadingScrollView>

        <FrameLayout
            android:id="@+id/controlsPanel"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:background="#FF000000"
            android:visibility="gone">

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:orientation="vertical"
                android:paddingStart="18dp"
                android:paddingEnd="18dp">

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="58dp"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <TextView
                        android:id="@+id/btnControlsBack"
                        android:layout_width="44dp"
                        android:layout_height="44dp"
                        android:gravity="center"
                        android:fontFamily="sans-serif"
                        android:text="‹"
                        android:textColor="#FFFFFFFF"
                        android:textSize="36sp"
                        android:clickable="true"
                        android:focusable="true" />

                    <TextView
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:gravity="center"
                        android:fontFamily="@font/doto"
                        android:text="CONTROLS"
                        android:textColor="#FFFFFFFF"
                        android:textSize="17sp"
                        android:letterSpacing="0.08" />

                    <View
                        android:layout_width="44dp"
                        android:layout_height="1dp" />
                </LinearLayout>

                <ScrollView
                    android:layout_width="match_parent"
                    android:layout_height="0dp"
                    android:layout_weight="1"
                    android:fillViewport="true"
                    android:scrollbars="none">

                    <LinearLayout
                        android:id="@+id/featureList"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:orientation="vertical"
                        android:paddingTop="8dp"
                        android:paddingBottom="32dp" />
                </ScrollView>
            </LinearLayout>
        </FrameLayout>

        <FrameLayout
            android:id="@+id/noiseSheet"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:visibility="gone">

            <View
                android:id="@+id/noiseScrim"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:background="#AA000000"
                android:clickable="true"
                android:focusable="true" />

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_gravity="bottom"
                android:background="@drawable/nothing_sheet_bg"
                android:orientation="vertical"
                android:paddingStart="22dp"
                android:paddingEnd="22dp"
                android:paddingTop="12dp"
                android:paddingBottom="26dp">

                <View
                    android:layout_width="36dp"
                    android:layout_height="4dp"
                    android:layout_gravity="center"
                    android:background="#FF666666" />

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="58dp"
                    android:layout_marginTop="4dp"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <TextView
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:fontFamily="@font/doto"
                        android:text="NOISE CONTROL"
                        android:textColor="#FFFFFFFF"
                        android:textSize="16sp"
                        android:letterSpacing="0.05" />

                    <TextView
                        android:id="@+id/btnNoiseClose"
                        android:layout_width="40dp"
                        android:layout_height="40dp"
                        android:gravity="center"
                        android:fontFamily="sans-serif-light"
                        android:text="×"
                        android:textColor="#FFFFFFFF"
                        android:textSize="28sp"
                        android:clickable="true"
                        android:focusable="true" />
                </LinearLayout>

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginBottom="16dp"
                    android:fontFamily="@font/doto"
                    android:text="Choose your listening mode"
                    android:textColor="#FF888888"
                    android:textSize="11sp" />

                <LinearLayout
                    android:id="@+id/ancRow"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:paddingTop="8dp"
                    android:paddingBottom="10dp">

                    <FrameLayout
                        android:id="@+id/ancSlot"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content" />
                </LinearLayout>

                <TextView
                    android:id="@+id/btnAdvancedNoise"
                    android:layout_width="match_parent"
                    android:layout_height="48dp"
                    android:layout_marginTop="12dp"
                    android:background="@drawable/nothing_outline_pill"
                    android:gravity="center"
                    android:fontFamily="@font/doto"
                    android:text="MORE SOUND CONTROLS"
                    android:textColor="#FFCCCCCC"
                    android:textSize="11sp"
                    android:clickable="true"
                    android:focusable="true" />
            </LinearLayout>
        </FrameLayout>
    </FrameLayout>
</LinearLayout>
''')

    rel = "app/src/main/res/layout/activity_main.xml"
    update_card = '''                <LinearLayout
                    android:id="@+id/updateCard"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginBottom="14dp"
                    android:background="@drawable/nothing_update_card"
                    android:orientation="vertical"
                    android:padding="16dp"
                    android:visibility="gone">

                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:fontFamily="@font/doto"
                        android:text="LATEST RELEASE AVAILABLE"
                        android:textColor="#FFFFFFFF"
                        android:textSize="13sp"
                        android:letterSpacing="0.04" />

                    <TextView
                        android:id="@+id/updateVersion"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="4dp"
                        android:fontFamily="@font/doto"
                        android:textColor="#FF999999"
                        android:textSize="11sp" />

                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="42dp"
                        android:layout_marginTop="12dp"
                        android:orientation="horizontal">

                        <TextView
                            android:id="@+id/updateNow"
                            android:layout_width="0dp"
                            android:layout_height="match_parent"
                            android:layout_weight="1"
                            android:layout_marginEnd="5dp"
                            android:background="@drawable/nothing_outline_pill"
                            android:gravity="center"
                            android:fontFamily="@font/doto"
                            android:text="UPDATE NOW"
                            android:textColor="#FFFFFFFF"
                            android:textSize="11sp"
                            android:clickable="true"
                            android:focusable="true" />

                        <TextView
                            android:id="@+id/updateLater"
                            android:layout_width="82dp"
                            android:layout_height="match_parent"
                            android:layout_marginStart="5dp"
                            android:background="@drawable/nothing_outline_pill"
                            android:gravity="center"
                            android:fontFamily="@font/doto"
                            android:text="LATER"
                            android:textColor="#FFAAAAAA"
                            android:textSize="11sp"
                            android:clickable="true"
                            android:focusable="true" />
                    </LinearLayout>
                </LinearLayout>

'''
    replace_once(
        rel,
        "                <LinearLayout\n                    android:id=\"@+id/batteryCard\"",
        update_card + "                <LinearLayout\n                    android:id=\"@+id/batteryCard\""
    )

    # The ANC sheet follows the Nothing app's order: cancelling, transparency, off, adaptive.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    main = read(rel)
    old_segments = '''        val ANC_SEGMENTS = listOf(
            Triple("Off", R.string.anc_seg_off, R.drawable.ic_noise_off),
            Triple("ANC", R.string.anc_seg_anc, R.drawable.ic_mode_anc_medium),
            Triple("Adaptive", R.string.anc_seg_adapt, R.drawable.ic_adaptive),
            Triple("Transparency", R.string.anc_seg_trans, R.drawable.ic_transparency)
        )'''
    new_segments = '''        val ANC_SEGMENTS = listOf(
            Triple("ANC", R.string.anc_seg_anc, R.drawable.ic_mode_anc_medium),
            Triple("Transparency", R.string.anc_seg_trans, R.drawable.ic_transparency),
            Triple("Off", R.string.anc_seg_off, R.drawable.ic_noise_off)
        )'''
    if main.count(old_segments) != 1:
        raise RuntimeError("Could not locate the current ANC segment order")
    main = main.replace(old_segments, new_segments)

    # Wire the new surface to the existing real controls and their existing screen.
    marker = "        val initial = WidgetStateStore.read(this)"
    handlers = '''        findViewById<View>(R.id.btnEqualizer).setOnClickListener {
            startActivity(Intent(this, EqActivity::class.java))
        }
        val controlsPanel = findViewById<View>(R.id.controlsPanel)
        val noiseSheet = findViewById<View>(R.id.noiseSheet)
        findViewById<View>(R.id.btnControls).setOnClickListener {
            controlsPanel.visibility = View.VISIBLE
        }
        findViewById<View>(R.id.btnControlsBack).setOnClickListener {
            controlsPanel.visibility = View.GONE
        }
        findViewById<View>(R.id.btnNoiseControl).setOnClickListener {
            noiseSheet.visibility = View.VISIBLE
        }
        findViewById<View>(R.id.btnNoiseClose).setOnClickListener {
            noiseSheet.visibility = View.GONE
        }
        findViewById<View>(R.id.noiseScrim).setOnClickListener {
            noiseSheet.visibility = View.GONE
        }
        findViewById<View>(R.id.btnAdvancedNoise).setOnClickListener {
            noiseSheet.visibility = View.GONE
            controlsPanel.visibility = View.VISIBLE
        }

'''
    if main.count(marker) != 1:
        raise RuntimeError("Could not find the MainActivity initialization insertion point")
    main = main.replace(marker, handlers + marker)
    back_marker = "    override fun onDestroy() {"
    back_handler = '''    @SuppressLint("GestureBackNavigation")
    @Deprecated("Use the in-app back controls")
    override fun onBackPressed() {
        val noise = findViewById<View>(R.id.noiseSheet)
        if (noise?.visibility == View.VISIBLE) {
            noise.visibility = View.GONE
            return
        }
        val controls = findViewById<View>(R.id.controlsPanel)
        if (controls?.visibility == View.VISIBLE) {
            controls.visibility = View.GONE
            return
        }
        super.onBackPressed()
    }

'''
    if main.count(back_marker) != 1:
        raise RuntimeError("Could not locate MainActivity.onDestroy")
    main = main.replace(back_marker, back_handler + back_marker)

    # Visible update card: checks this app's GitHub releases, dismisses only the current version,
    # and launches the existing download/checksum/signature-verified installer.
    update_import = "import android.os.Build\n"
    if main.count(update_import) != 1:
        raise RuntimeError("MainActivity import insertion point not unique")
    # No extra imports are required for the update card.

    update_fields = r"""    private var updateCardChecking = false
    private val updateCardPoll = object : Runnable {
        override fun run() {
            checkForUpdateCard()
            window.decorView.postDelayed(this, 15 * 60 * 1000L)
        }
    }

    private fun checkForUpdateCard() {
        val card = findViewById<View>(R.id.updateCard) ?: return
        val prefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!prefs.getBoolean(UpdateChecker.KEY_AUTO, true)) {
            card.visibility = View.GONE
            return
        }
        if (updateCardChecking) return
        updateCardChecking = true
        Thread {
            val release = runCatching { UpdateChecker.fetch(UpdateChecker.beta(this)) }.getOrNull()
            runOnUiThread {
                updateCardChecking = false
                if (isFinishing || isDestroyed) return@runOnUiThread
                if (release == null) return@runOnUiThread
                val dismissed = prefs.getString("airbuds7UpdateDismissedTag", null)
                if (!UpdateChecker.isNewer(release.tag, UpdateChecker.installed(this)) ||
                    dismissed == release.tag) {
                    card.visibility = View.GONE
                    return@runOnUiThread
                }
                findViewById<TextView>(R.id.updateVersion).text = "${release.tag}"
                card.visibility = View.VISIBLE
            }
        }.apply { isDaemon = true }.start()
    }

"""
    main_marker = "    override fun onDestroy() {"
    if main.count(main_marker) != 1:
        raise RuntimeError("Could not insert update card logic in MainActivity")
    main = main.replace(main_marker, update_fields + main_marker)

    val = '''        findViewById<View>(R.id.btnAdvancedNoise).setOnClickListener {
            noiseSheet.visibility = View.GONE
            controlsPanel.visibility = View.VISIBLE
        }

'''
    val_new = val + '''        findViewById<View>(R.id.updateNow).setOnClickListener {
            startActivity(Intent(this, UpdateActivity::class.java).putExtra(UpdateActivity.EXTRA_DOWNLOAD, true))
        }
        findViewById<View>(R.id.updateLater).setOnClickListener {
            val tag = findViewById<TextView>(R.id.updateVersion).text.toString()
            getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).edit()
                .putString("airbuds7UpdateDismissedTag", tag)
                .putString(UpdateChecker.KEY_ANNOUNCED, tag)
                .putString(UpdateChecker.KEY_DIALOG_SHOWN, tag)
                .apply()
            findViewById<View>(R.id.updateCard).visibility = View.GONE
        }

'''
    if main.count(val) != 1:
        raise RuntimeError("Could not wire update card click handlers")
    main = main.replace(val, val_new)

    old_check = """        UpdateChecker.maybeAutoCheck(this) {
            (BottomSheetDialog.open == 0 && hasWindowFocus() && !isFinishing).also { if (it) promptShown = true }
        }"""
    if main.count(old_check) != 1:
        raise RuntimeError("Could not replace legacy modal auto-update prompt")
    main = main.replace(old_check, """        UpdateChecker.syncBackground(this)
        window.decorView.removeCallbacks(updateCardPoll)
        updateCardPoll.run()""")
    pause = """    override fun onPause() {
        super.onPause()"""
    pause_new = """    override fun onPause() {
        window.decorView.removeCallbacks(updateCardPoll)
        super.onPause()"""
    if main.count(pause) != 1:
        raise RuntimeError("Could not add update polling lifecycle cleanup")
    main = main.replace(pause, pause_new)

    write(rel, main)


    # ---------------- Nothing-style AirBuds dashboard and fast first launch ----------------
    # The Air7 app keeps its own Bluetooth engine and data handlers, but no longer opens
    # QuickBuds' seven-page setup/privacy wizard or its launch-time diagnostic prompts.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    main = read(rel)

    replace_once(
        rel,
        "        ThemeRes.select(this)\n\n        super.onCreate(savedInstanceState)",
        """        // One-time visual migration: use the Nothing OS Doto dot-matrix visual system while
        // preserving the user's selected OLED/colour palette and accent.
        val air7Look = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!air7Look.getBoolean("air7NothingUiV3", false)) {
            air7Look.edit().putBoolean("styleNothing", true)
                .putBoolean("styleGlass", false)
                .putBoolean("air7NothingUiV3", true).apply()
        }
        ThemeRes.select(this)

        super.onCreate(savedInstanceState)"""
    )
    replace_once(
        rel,
        """        // First start: the setup runs first and opens this screen when it ends.
        // A refused start (report 67: display 6) keeps this screen instead of crashing.
        if (!SetupActivity.done(this) && SetupActivity.start(this)) {
            finish()
            return
        }

""",
        ""
    )
    replace_once(rel, "        maybeShowCrashReport()\n", "")
    replace_once(rel, "    private var goldenSubtitle: TextView? = null\n",
                 "    private var goldenSubtitle: TextView? = null\n" +
                 "    private var bassSwitch: Switch? = null\n" +
                 "    private var bassSubtitle: TextView? = null\n")
    replace_once(rel, "    private val CARD_ANIM_MS = 240L", "    private val CARD_ANIM_MS = 90L")

    # Wire the real spatial-audio On/Off control on the dedicated Nothing-style card.
    replace_once(
        rel,
        "        buildAnc()\n",
        """        buildAnc()
        spatialSubtitle = findViewById<TextView>(R.id.spatialStatus)
        findViewById<TextView>(R.id.spatialModeOn).setOnClickListener { setSpatial(1) }
        findViewById<TextView>(R.id.spatialModeOff).setOnClickListener { setSpatial(0) }
"""
    )
    replace_once(
        rel,
        "        btnDevTools = findViewById<ImageButton>(R.id.btnDevTools)\n",
        "        btnDevTools = findViewById<ImageButton>(R.id.btnDevTools)\n" +
        "        btnDevTools.visibility = View.GONE\n"
    )

    # Keep only the controls shown in the supplied Nothing app screenshots.
    replace_section(
        rel,
        "    private fun buildFeatureRows() {",
        "    /** True while a switch is being set from code, so its listener does not send a write. */",
        '''    private fun buildFeatureRows() {
        featureRows.clear()
        gameSwitch = null
        gameSubtitle = null
        hiresSwitch = null
        hiresSubtitle = null
        spatialSwitch = null
        goldenSwitch = null
        windSwitch = null
        windSubtitle = null
        goldenSubtitle = null
        bassSwitch = null
        bassSubtitle = null

        // Low latency: this is the Air7 equivalent of the screenshot's Channel Hop tile.
        val lowLatency = SettingRowFactory.buildSwitch(this, gameModeOn)
        gameSwitch = lowLatency
        (lowLatency as RequestSwitch).onRequest = { wantOn ->
            if (wantOn != gameModeOn) toggleGameMode(wantOn)
        }
        val lowLatencyRow = SettingRowFactory.build(
            this, R.drawable.ic_bolt, R.string.row_game_title, R.string.row_game_sub, lowLatency
        ) { lowLatency.performClick() }
        lowLatencyRow.findViewWithTag<TextView>(SettingRowFactory.TITLE_TAG)?.text = "Low latency"
        addRow("game", lowLatencyRow)

        // The Air7 exposes 3D audio as a real On/Off switch, not head-tracking/fixed modes.
        val spatial = SettingRowFactory.buildSwitch(this, false)
        spatialSwitch = spatial
        (spatial as RequestSwitch).onRequest = { wantOn -> setSpatial(if (wantOn) 1 else 0) }

        // Three-band Bass enhancement; its sliders and presets open in the Equaliser screen.
        val bass = SettingRowFactory.buildSwitch(this, false)
        bassSwitch = bass
        (bass as RequestSwitch).onRequest = { wantOn ->
            if (::manager.isInitialized && manager.isConnected()) manager.setFeature(Feature.BASSWAVE, wantOn)
        }
        val bassRow = SettingRowFactory.build(
            this, R.drawable.ic_equalizer, R.string.eq_basswave, R.string.eq_basswave_sub, bass
        ) { startActivity(Intent(this, EqActivity::class.java)) }
        bassRow.findViewWithTag<TextView>(SettingRowFactory.TITLE_TAG)?.text = "Bass enhancement"
        bassSubtitle = bassRow.findViewWithTag(SettingRowFactory.SUBTITLE_TAG)
        addRow("bassWave", bassRow)

        val equaliserRow = SettingRowFactory.build(
            this, R.drawable.ic_equalizer, R.string.row_eq_title, R.string.row_eq_sub,
            SettingRowFactory.buildChevron(this)
        ) { startActivity(Intent(this, EqActivity::class.java)) }
        equaliserRow.findViewWithTag<TextView>(SettingRowFactory.TITLE_TAG)?.text = "Equaliser"
        addRow("eq", equaliserRow)

        val controlsRow = SettingRowFactory.build(
            this, R.drawable.ic_gesture, R.string.row_gesture_title, R.string.row_gesture_sub,
            SettingRowFactory.buildChevron(this)
        ) { startActivity(Intent(this, GestureActivity::class.java)) }
        controlsRow.findViewWithTag<TextView>(SettingRowFactory.TITLE_TAG)?.text = "Controls"
        addRow("controls", controlsRow)

        if (::manager.isInitialized) onFeatureStates(manager.featureStates)
        layoutFeatureRows()
    }

'''
    )

    # Convert QuickBuds' long vertical list into compact Nothing-like two-column tiles.
    replace_section(
        rel,
        "    private fun layoutFeatureRows(rows: Set<String> = rowsOf(this)) {",
        "    // ==================== Permissions / connection ====================",
        '''    private fun layoutFeatureRows(rows: Set<String> = rowsOf(this)) {
        featureList.removeAllViews()
        val visible = listOf(
            "bassWave" to (RowRules.BASS_WAVE in rows || RowRules.BASS_BANDS in rows),
            "eq" to (RowRules.EQ in rows),
            "game" to (RowRules.GAME in rows),
            "controls" to (RowRules.CONTROLS in rows)
        ).filter { it.second }.map { it.first }

        var pair: LinearLayout? = null
        for ((index, key) in visible.withIndex()) {
            if (index % 2 == 0) {
                pair = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = android.view.Gravity.TOP
                    layoutParams = LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
                    ).apply { topMargin = ThemeRes.dp(this@MainActivity, 8f) }
                }
                featureList.addView(pair)
            }
            val tile = featureRows[key] as? LinearLayout ?: continue
            makeNothingTile(tile)
            (tile.parent as? android.view.ViewGroup)?.removeView(tile)
            val lp = LinearLayout.LayoutParams(0, ThemeRes.dp(this, 142f), 1f)
            lp.marginEnd = ThemeRes.dp(this, 5f)
            lp.marginStart = ThemeRes.dp(this, 5f)
            pair?.addView(tile, lp)
        }
        if (visible.size % 2 == 1) {
            pair?.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f).apply {
                marginStart = ThemeRes.dp(this@MainActivity, 5f)
                marginEnd = ThemeRes.dp(this@MainActivity, 5f)
            })
        }
        featureList.visibility = if (visible.isEmpty()) View.GONE else View.VISIBLE
        ancRow.visibility = if (RowRules.ANC in rows) View.VISIBLE else View.GONE
        findViewById<View>(R.id.spatialCard).visibility =
            if (RowRules.SPATIAL in rows) View.VISIBLE else View.GONE
        setEnabledDeep(featureList, connectedUi != false)
        paintSpatial()
    }

    /** Re-shapes an existing, working QuickBuds row into a compact Nothing-style control tile. */
    private fun makeNothingTile(tile: LinearLayout) {
        if (tile.tag == "air7-nothing-tile") return
        if (tile.childCount < 2) return
        val icon = tile.getChildAt(0) as? ImageView
        val textColumn = tile.getChildAt(1) as? LinearLayout ?: return
        val trailing = tile.getChildAt(tile.childCount - 1)
        tile.removeAllViews()
        val dp = { v: Float -> ThemeRes.dp(this, v) }
        val palette = ThemeRes.palette(this)
        tile.orientation = LinearLayout.VERTICAL
        tile.gravity = android.view.Gravity.START
        tile.minimumHeight = dp(142f)
        tile.setPadding(dp(15f), dp(14f), dp(15f), dp(12f))
        tile.background = ThemeRes.ripple(
            this, ThemeRes.card(this, 20f, android.graphics.Color.rgb(22, 22, 22), true)
        )
        textColumn.layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f
        )
        textColumn.findViewWithTag<TextView>(SettingRowFactory.TITLE_TAG)?.apply {
            textSize = 15f
            typeface = ThemeRes.medium(this@MainActivity)
        }
        textColumn.findViewWithTag<TextView>(SettingRowFactory.SUBTITLE_TAG)?.apply {
            textSize = 12f
            setPadding(0, dp(3f), 0, 0)
        }
        tile.addView(textColumn)
        val footer = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = android.view.Gravity.CENTER_VERTICAL
        }
        if (icon != null) {
            icon.layoutParams = LinearLayout.LayoutParams(dp(24f), dp(24f))
            footer.addView(icon)
        }
        footer.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        if (trailing != null) {
            footer.addView(trailing, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
            ))
        }
        tile.addView(footer, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ))
        tile.tag = "air7-nothing-tile"
    }'''
    )

    # Give spatial audio the visual state of the Nothing mode selector, while sending the
    # Air7's actual spatial feature command.
    replace_section(
        rel,
        "    private fun paintSpatial() {",
        "    /** HeyMelody-style warning before any write that makes the buds reconnect.",
        '''    private fun paintSpatial() {
        if (!::manager.isInitialized || connectedUi == false || !manager.isConnected()) {
            spatialSubtitle?.text = "Connect earbuds to use 3D audio"
            paintSpatialChip(R.id.spatialModeOn, false)
            paintSpatialChip(R.id.spatialModeOff, false)
            return
        }
        val enabled = spatialOn()
        spatialSwitch?.let { setSwitchFromBuds(it, enabled) }
        spatialSubtitle?.text = if (enabled) "On" else "Off"
        paintSpatialChip(R.id.spatialModeOn, enabled)
        paintSpatialChip(R.id.spatialModeOff, !enabled)
    }

    private fun paintSpatialChip(id: Int, selected: Boolean) {
        val button = findViewById<TextView>(id) ?: return
        val palette = ThemeRes.palette(this)
        button.background = ThemeRes.ripple(
            this,
            ThemeRes.card(
                this, 18f,
                if (selected) palette.accent else android.graphics.Color.rgb(22, 22, 22),
                true
            )
        )
        button.setTextColor(if (selected) android.graphics.Color.WHITE else palette.textSecondary)
    }'''
    )

    # Wire the BassWave state to the switch on the dashboard.
    replace_once(
        rel,
        "        states[Feature.WIND_NOISE]?.let { v ->\n            windSwitch?.let { setSwitchFromBuds(it, v == 1) }\n        }\n",
        "        states[Feature.WIND_NOISE]?.let { v ->\n            windSwitch?.let { setSwitchFromBuds(it, v == 1) }\n        }\n" +
        "        states[Feature.BASSWAVE]?.let { v ->\n            bassSwitch?.let { setSwitchFromBuds(it, v == 1) }\n        }\n"
    )
    replace_once(
        rel,
        "    /**\n     * The engine says a tapped setting is being applied: a slow write shows \"Applying…\"",
        "    override fun onEqState() {\n" +
        "        val bassValue = manager.featureStates[Feature.BASSWAVE] ?: return\n" +
        "        bassSwitch?.let { setSwitchFromBuds(it, bassValue == 1) }\n" +
        "    }\n\n" +
        "    /**\n     * The engine says a tapped setting is being applied: a slow write shows \"Applying…\""
    )
    replace_once(
        rel,
        "            Feature.WIND_NOISE -> { sw = windSwitch; sub = windSubtitle }\n",
        "            Feature.WIND_NOISE -> { sw = windSwitch; sub = windSubtitle }\n" +
        "            Feature.BASSWAVE -> { sw = bassSwitch; sub = bassSubtitle }\n"
    )
    replace_once(
        rel,
        "            Feature.WIND_NOISE -> sub?.setText(R.string.row_wind_noise_sub)\n",
        "            Feature.WIND_NOISE -> sub?.setText(R.string.row_wind_noise_sub)\n" +
        "            Feature.BASSWAVE -> sub?.setText(R.string.eq_basswave_sub)\n"
    )

    # No setup wizard, telemetry prompt, support popup, model-test prompt or launch diagnostic.
    replace_once(
        rel,
        "    private fun scheduleAskTest() {\n        if (askTestPending || promptShown) return\n        askTestPending = true\n        featureList.postDelayed(askTest, 3000)\n    }",
        "    private fun scheduleAskTest() = Unit"
    )
    # Do not run a device-codec discovery round trip on the home screen; it remains available
    # inside the Equaliser/codec settings screen when needed.
    replace_once(
        rel,
        """        // A support card shows only when the buds have been connected and idle for 3 s.
        window.decorView.postDelayed({
            if (!isFinishing && !isDestroyed && ::manager.isInitialized && manager.isConnected()) SupportAsk.maybeShow(this)
        }, 3000)
""",
        ""
    )
    replace_once(
        rel,
        """        btnDevTools.visibility = if (getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
                .getBoolean(SettingsActivity.KEY_DEV_TOOLS_BUTTON, false)) View.VISIBLE else View.GONE""",
        "        btnDevTools.visibility = View.GONE"
    )
    replace_once(
        rel,
        """        // The phone may have changed its codec while the app was away, or does so when a stream starts.
        refreshCodecRow()
        val filter = IntentFilter(android.bluetooth.BluetoothA2dp.ACTION_PLAYING_STATE_CHANGED)
        // The Bluetooth stack sends ACTION_PLAYING_STATE_CHANGED from its own process, so a not-exported receiver never gets it. The action is protected.
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(a2dpReceiver, filter, RECEIVER_EXPORTED) else registerReceiver(a2dpReceiver, filter)
""",
        ""
    )
    replace_once(
        rel,
        "        try { unregisterReceiver(a2dpReceiver) } catch (_: IllegalArgumentException) {}\n",
        ""
    )
    # Update checks still happen automatically, but after the first paint and on a six-hour interval.
    replace_once(rel, "            window.decorView.postDelayed(this, 15 * 60 * 1000L)",
                 "            window.decorView.postDelayed(this, 6 * 60 * 60 * 1000L)")
    replace_once(rel, "        updateCardPoll.run()",
                 "        window.decorView.postDelayed(updateCardPoll, 1800L)")

    # No notification permission prompt at first open. Android still posts the foreground-service
    # notification; users can grant notification access later through Android Settings.
    replace_once(
        rel,
        """            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) needed.add(Manifest.permission.POST_NOTIFICATIONS)
""",
        ""
    )

    # Match the provided Nothing layout with normal sans-serif typography and four large tiles.
    write("app/src/main/res/layout/activity_main.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/mainLayout"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="?attr/appColorBg"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="58dp"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:text="AirBuds 7"
            android:textColor="?attr/appColorTextPrimary"
            android:textSize="21sp"
            android:fontFamily="sans-serif-medium" />

        <LinearLayout
            android:id="@+id/connPill"
            android:layout_width="wrap_content"
            android:layout_height="38dp"
            android:gravity="center_vertical"
            android:orientation="horizontal"
            android:paddingStart="11dp"
            android:paddingEnd="12dp">

            <ImageView
                android:id="@+id/connDot"
                android:layout_width="8dp"
                android:layout_height="8dp"
                android:src="@drawable/ic_stat_buds"
                android:contentDescription="@null" />

            <TextView
                android:id="@+id/connText"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="7dp"
                android:text="CONNECT"
                android:textColor="?attr/appColorTextPrimary"
                android:textSize="11sp"
                android:fontFamily="sans-serif-medium" />
        </LinearLayout>

        <ImageButton
            android:id="@+id/btnSettings"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="@android:color/transparent"
            android:src="@drawable/ic_settings_cog"
            android:contentDescription="Settings"
            android:padding="10dp" />

        <ImageButton
            android:id="@+id/btnModel"
            android:layout_width="1dp"
            android:layout_height="1dp"
            android:visibility="gone"
            android:contentDescription="@null" />

        <ImageButton
            android:id="@+id/btnDevTools"
            android:layout_width="1dp"
            android:layout_height="1dp"
            android:visibility="gone"
            android:contentDescription="@null" />
    </LinearLayout>

    <ScrollView
        android:id="@+id/mainScroll"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:fillViewport="true"
        android:clipToPadding="false"
        android:scrollbars="none">

        <LinearLayout
            android:id="@+id/tiles"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:paddingBottom="18dp">

            <LinearLayout
                android:id="@+id/batteryCard"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical"
                android:gravity="center_horizontal"
                android:paddingTop="14dp"
                android:paddingBottom="16dp"
                android:background="?attr/appColorCard">

                <ImageView
                    android:id="@+id/air7Hero"
                    android:layout_width="180dp"
                    android:layout_height="124dp"
                    android:layout_marginTop="2dp"
                    android:scaleType="fitCenter"
                    android:src="@drawable/ic_airbuds7_hero"
                    android:contentDescription="realme Buds Air7 earbuds and case" />

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="3dp"
                    android:gravity="center"
                    android:text="MY EARPHONES"
                    android:textColor="?attr/appColorTextSecondary"
                    android:textSize="10sp"
                    android:letterSpacing="0.12"
                    android:fontFamily="sans-serif-medium" />

                <TextView
                    android:id="@+id/deviceNameText"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="4dp"
                    android:gravity="center"
                    android:text="@string/default_device_name"
                    android:textColor="?attr/appColorTextPrimary"
                    android:textSize="17sp"
                    android:fontFamily="sans-serif-medium"
                    android:singleLine="true"
                    android:ellipsize="end" />

                <FrameLayout
                    android:id="@+id/statusSlot"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="2dp" />
            </LinearLayout>

            <LinearLayout
                android:id="@+id/ancRow"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="12dp"
                android:orientation="vertical"
                android:paddingStart="15dp"
                android:paddingEnd="15dp"
                android:paddingTop="15dp"
                android:paddingBottom="14dp"
                android:background="?attr/appColorCard">

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:text="Noise cancellation"
                    android:textColor="?attr/appColorTextPrimary"
                    android:textSize="16sp"
                    android:fontFamily="sans-serif-medium" />

                <FrameLayout
                    android:id="@+id/ancSlot"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="10dp" />
            </LinearLayout>

            <LinearLayout
                android:id="@+id/spatialCard"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="12dp"
                android:orientation="vertical"
                android:padding="15dp"
                android:background="?attr/appColorCard">

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:gravity="center_vertical"
                    android:orientation="horizontal">

                    <TextView
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:text="Spatial audio"
                        android:textColor="?attr/appColorTextPrimary"
                        android:textSize="16sp"
                        android:fontFamily="sans-serif-medium" />

                    <TextView
                        android:id="@+id/spatialStatus"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:text="Off"
                        android:textColor="?attr/appColorTextSecondary"
                        android:textSize="12sp" />
                </LinearLayout>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="44dp"
                    android:layout_marginTop="12dp"
                    android:orientation="horizontal">

                    <TextView
                        android:id="@+id/spatialModeOn"
                        android:layout_width="0dp"
                        android:layout_height="match_parent"
                        android:layout_weight="1"
                        android:gravity="center"
                        android:text="ON"
                        android:textColor="?attr/appColorTextPrimary"
                        android:textSize="12sp"
                        android:fontFamily="sans-serif-medium"
                        android:clickable="true"
                        android:focusable="true" />

                    <TextView
                        android:id="@+id/spatialModeOff"
                        android:layout_width="0dp"
                        android:layout_height="match_parent"
                        android:layout_weight="1"
                        android:layout_marginStart="8dp"
                        android:gravity="center"
                        android:text="OFF"
                        android:textColor="?attr/appColorTextPrimary"
                        android:textSize="12sp"
                        android:fontFamily="sans-serif-medium"
                        android:clickable="true"
                        android:focusable="true" />
                </LinearLayout>
            </LinearLayout>

            <LinearLayout
                android:id="@+id/featureList"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="9dp"
                android:orientation="vertical"
                android:clipToPadding="false" />
        </LinearLayout>
    </ScrollView>

    <LinearLayout
        android:id="@+id/updateCard"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginBottom="8dp"
        android:background="@drawable/nothing_update_card"
        android:orientation="vertical"
        android:padding="14dp"
        android:visibility="gone">

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:text="UPDATE AVAILABLE"
            android:textColor="?attr/appColorTextPrimary"
            android:textSize="13sp"
            android:fontFamily="sans-serif-medium" />

        <TextView
            android:id="@+id/updateVersion"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:textColor="?attr/appColorTextSecondary"
            android:textSize="12sp" />

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="40dp"
            android:layout_marginTop="10dp"
            android:orientation="horizontal">

            <TextView
                android:id="@+id/updateNow"
                android:layout_width="0dp"
                android:layout_height="match_parent"
                android:layout_weight="1"
                android:background="@drawable/nothing_outline_pill"
                android:gravity="center"
                android:text="UPDATE NOW"
                android:textColor="?attr/appColorTextPrimary"
                android:textSize="11sp"
                android:fontFamily="sans-serif-medium"
                android:clickable="true"
                android:focusable="true" />

            <TextView
                android:id="@+id/updateLater"
                android:layout_width="84dp"
                android:layout_height="match_parent"
                android:layout_marginStart="8dp"
                android:background="@drawable/nothing_outline_pill"
                android:gravity="center"
                android:text="LATER"
                android:textColor="?attr/appColorTextSecondary"
                android:textSize="11sp"
                android:fontFamily="sans-serif-medium"
                android:clickable="true"
                android:focusable="true" />
        </LinearLayout>
    </LinearLayout>

    <!-- Compatibility targets for the old hidden shortcuts; the visible dashboard uses the
         direct Air7 feature tiles above. -->
    <TextView
        android:id="@+id/btnEqualizer"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone" />

    <TextView
        android:id="@+id/btnControls"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone" />

    <TextView
        android:id="@+id/btnNoiseControl"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone" />

    <FrameLayout
        android:id="@+id/controlsPanel"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone">

        <TextView
            android:id="@+id/btnControlsBack"
            android:layout_width="1dp"
            android:layout_height="1dp"
            android:visibility="gone" />
    </FrameLayout>

    <FrameLayout
        android:id="@+id/noiseSheet"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone">

        <View
            android:id="@+id/noiseScrim"
            android:layout_width="1dp"
            android:layout_height="1dp" />

        <TextView
            android:id="@+id/btnNoiseClose"
            android:layout_width="1dp"
            android:layout_height="1dp" />

        <TextView
            android:id="@+id/btnAdvancedNoise"
            android:layout_width="1dp"
            android:layout_height="1dp" />
    </FrameLayout>
</LinearLayout>
''')

    # A small local vector illustration avoids loading a remote asset and never blocks first paint.
    write("app/src/main/res/drawable/ic_airbuds7_hero.xml", '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="180dp"
    android:height="124dp"
    android:viewportWidth="360"
    android:viewportHeight="248">
    <path android:fillColor="#00000000" android:strokeColor="#FF777777"
        android:strokeWidth="5" android:strokeLineCap="round"
        android:pathData="M78,107 C88,58 132,36 180,36 C228,36 272,58 282,107" />
    <path android:fillColor="#FF252525" android:strokeColor="#FF8A8A8A"
        android:strokeWidth="4" android:pathData="M52,129 C52,116 64,106 80,106 L280,106 C296,106 308,116 308,129 L298,196 C296,211 284,222 268,222 L92,222 C76,222 64,211 62,196 Z" />
    <path android:fillColor="#FF3A3A3A" android:strokeColor="#FF8B8B8B"
        android:strokeWidth="3" android:pathData="M65,125 C67,109 82,98 99,98 L261,98 C278,98 293,109 295,125 L291,143 L69,143 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#FFAAAAAA"
        android:strokeWidth="4" android:pathData="M90,151 L270,151" />
    <path android:fillColor="#FFD71920" android:pathData="M170,184 a10,10 0,1 0,20 0 a10,10 0,1 0,-20 0" />
    <path android:fillColor="#FFE7E7E7" android:strokeColor="#FF8D8D8D"
        android:strokeWidth="3" android:pathData="M119,29 C105,28 97,39 98,52 L101,78 C102,93 111,102 125,101 C139,100 145,89 143,76 L140,50 C139,38 132,30 119,29 Z" />
    <path android:fillColor="#FFE7E7E7" android:strokeColor="#FF8D8D8D"
        android:strokeWidth="3" android:pathData="M241,29 C255,28 263,39 262,52 L259,78 C258,93 249,102 235,101 C221,100 215,89 217,76 L220,50 C221,38 228,30 241,29 Z" />
    <path android:fillColor="#FFBEBEBE" android:pathData="M121,83 L121,132 C121,143 126,149 135,149 C144,149 149,142 149,132 L149,85 Z" />
    <path android:fillColor="#FFBEBEBE" android:pathData="M239,83 L239,132 C239,143 234,149 225,149 C216,149 211,142 211,132 L211,85 Z" />
    <path android:fillColor="#FF111111" android:pathData="M108,51 C113,42 126,42 132,52 L136,61 L109,65 Z" />
    <path android:fillColor="#FF111111" android:pathData="M252,51 C247,42 234,42 228,52 L224,61 L251,65 Z" />
</vector>
''')

    # The setup activity no longer launches on first run; remove its manifest registration so R8
    # can strip the old wizard and its privacy-only onboarding screens from the final APK.
    rel = "app/src/main/AndroidManifest.xml"
    manifest = read(rel)
    setup_entry = """        <activity
            android:name=".ui.SetupActivity"
            android:exported="false"
            android:screenOrientation="portrait" />

"""
    if manifest.count(setup_entry) != 1:
        raise RuntimeError("Could not remove the first-run SetupActivity manifest entry")
    write(rel, manifest.replace(setup_entry, ""))

    # HomeLayoutActivity was only reachable from the inherited Settings menu (now removed).
    # Drop its activity/source; the actual Android home-screen widget providers remain intact.
    home_source = root / "app/src/main/kotlin/com/spizganed/quickbuds/ui/HomeLayoutActivity.kt"
    if home_source.exists():
        home_source.unlink()
    home_entry = """        <activity
            android:name=".ui.HomeLayoutActivity"
            android:exported="false"
            android:screenOrientation="portrait" />

"""
    rel = "app/src/main/AndroidManifest.xml"
    manifest = read(rel)
    if manifest.count(home_entry) != 1:
        raise RuntimeError("Could not remove the unused HomeLayoutActivity manifest entry")
    write(rel, manifest.replace(home_entry, ""))

    # Replace the large inherited Settings menu with just the two groups requested:
    # appearance (Themes, colors & styles) and Privacy & updates.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/SettingsActivity.kt"
    settings = read(rel)
    replace_section(
        rel,
        "    override fun onCreate(savedInstanceState: Bundle?) {",
        "    private var themeSubtitle: android.widget.TextView? = null",
        '''    override fun onCreate(savedInstanceState: Bundle?) {
        ThemeRes.select(this)
        super.onCreate(savedInstanceState)

        val root = SettingRowFactory.screen(this)
        root.addView(SettingRowFactory.title(this, R.string.settings_title))

        val themeRow = SettingRowFactory.build(
            this, R.drawable.ic_palette, R.string.theme_title, 0,
            SettingRowFactory.buildChevron(this)
        ) { startActivity(Intent(this, ThemeActivity::class.java)) }
        themeSubtitle = SettingRowFactory.subtitle(this, themeRow)

        val privacyRow = SettingRowFactory.build(
            this, R.drawable.ic_shield, R.string.about_privacy_title, R.string.settings_privacy_sub,
            SettingRowFactory.buildChevron(this)
        ) { startActivity(Intent(this, PrivacyActivity::class.java)) }

        val updateRow = SettingRowFactory.build(
            this, R.drawable.ic_update, R.string.row_update_title, R.string.update_row_desc,
            SettingRowFactory.buildChevron(this)
        ) { startActivity(Intent(this, UpdateActivity::class.java)) }

        root.addView(SettingRowFactory.sectionLabel(this, R.string.settings_appearance))
        root.addView(SettingRowFactory.card(this).apply { SettingRowFactory.addRow(this, themeRow) })
        root.addView(SettingRowFactory.sectionLabel(this, R.string.settings_app))
        root.addView(SettingRowFactory.card(this).apply {
            SettingRowFactory.addRow(this, privacyRow)
            SettingRowFactory.addRow(this, updateRow)
        })
        setContentView(SettingRowFactory.page(root))
    }

'''
    )

    # The UI uses real Air7 modes only: ANC, Transparency and Off. Adaptive remains understood
    # by the protocol/status code, but maps to the ANC choice instead of a fake fourth tile.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    main = read(rel)
    replace_once(
        rel,
        '        "Adaptive" -> "Adaptive"',
        '        "Adaptive" -> "ANC"'
    )

    # Theme/layout styling: keep the OLED palette and accent, but use rounded Nothing-style cards.
    replace_once(
        rel,
        "        featureList.background = ThemeRes.group(this)\n        featureList.clipToOutline = true",
        "        featureList.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)\n" +
        "        featureList.clipToOutline = false\n" +
        "        val nothingSurface = android.graphics.Color.rgb(20, 20, 20)\n" +
        "        findViewById<View>(R.id.batteryCard).background = ThemeRes.card(this, 22f, nothingSurface, true)\n" +

        "        findViewById<View>(R.id.spatialCard).background = ThemeRes.card(this, 22f, nothingSurface, true)"
    )



    # Remove the decorative earbud image at the top of the dashboard; show the device name
    # and battery status directly instead, saving vertical space and drawing work.
    rel = "app/src/main/res/layout/activity_main.xml"
    dashboard = read(rel)
    hero = '''                <ImageView
                    android:id="@+id/air7Hero"
                    android:layout_width="180dp"
                    android:layout_height="124dp"
                    android:layout_marginTop="2dp"
                    android:scaleType="fitCenter"
                    android:src="@drawable/ic_airbuds7_hero"
                    android:contentDescription="realme Buds Air7 earbuds and case" />

'''
    if dashboard.count(hero) != 1:
        raise RuntimeError("Could not remove the dashboard earbud illustration")
    dashboard = dashboard.replace(hero, "")
    dashboard = dashboard.replace('android:paddingTop="14dp"', 'android:paddingTop="8dp"')
    dashboard = dashboard.replace('android:paddingBottom="16dp"', 'android:paddingBottom="10dp"')
    write(rel, dashboard)
    unused_hero = root / "app/src/main/res/drawable/ic_airbuds7_hero.xml"
    if unused_hero.exists():
        unused_hero.unlink()

    # Reapply the Nothing dotted ANC panel after the legacy helper sets its own background.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    replace_once(
        rel,
        "        SettingRowFactory.noiseCard(ancRow)\n",
        "        SettingRowFactory.noiseCard(ancRow)\n" +
        "        ancRow.background = ThemeRes.card(this, 22f, android.graphics.Color.rgb(20, 20, 20), true)\n"
    )

    # Use the Nothing dot font consistently, including TextViews that had explicit
    # sans-serif overrides. The model selector is unnecessary in an Air7-only app.
    rel = "app/src/main/res/layout/activity_main.xml"
    dashboard = read(rel)
    for old, new in [
        ('android:text="AirBuds 7"', 'android:text="AIRBUDS"'),
        ('android:text="MY EARPHONES"', 'android:text="BATTERY"'),
        ('android:fontFamily="sans-serif-medium"', 'android:fontFamily="@font/doto"'),
        ('android:textSize="21sp"', 'android:textSize="19sp"'),
    ]:
        count = dashboard.count(old)
        if count < 1:
            raise RuntimeError(f"Nothing dashboard: missing expected style {old!r}")
        dashboard = dashboard.replace(old, new)
    write(rel, dashboard)



    # ---------------- Ultra-fast Airbuds interactions ----------------
    # Motion remains perceptible but finishes in roughly 30-60 ms.
    # Do not shorten Bluetooth command retries, protocol waits, or background polling.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/Motion.kt"
    for old, new in [
        ("const val PRESS_MS = 90L", "const val PRESS_MS = 30L"),
        ("const val FAST_MS = 150L", "const val FAST_MS = 35L"),
        ("const val STANDARD_MS = 220L", "const val STANDARD_MS = 45L"),
        ("const val OPEN_MS = 280L", "const val OPEN_MS = 55L"),
        ("const val CLOSE_MS = 200L", "const val CLOSE_MS = 40L"),
        ("const val SPRING_MS = 320L", "const val SPRING_MS = 55L"),
    ]:
        replace_once(rel, old, new)

    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/AncSegmentedView.kt"
    for old, new in [
        ("duration = 200", "duration = 45"),
        ("duration = 320", "duration = 55"),
        ("duration = if (to > 0f) 320 else 180", "duration = if (to > 0f) 55 else 35"),
        ("duration = 250", "duration = 45"),
        ("it.animatedFraction * 250f", "it.animatedFraction * 45f"),
        ("animatePress(1f, 100)", "animatePress(1f, 30)"),
        ("animatePress(0f, 150)", "animatePress(0f, 40)"),
    ]:
        replace_once(rel, old, new)

    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    # The prune step above shortens the main card fade from 240 to 90 ms.
    replace_once(rel, "private val CARD_ANIM_MS = 90L", "private val CARD_ANIM_MS = 35L")
    replace_once(rel, "private const val LEVELS_OPEN_MS = 240L", "private const val LEVELS_OPEN_MS = 50L")
    replace_once(rel, "private const val LEVELS_CLOSE_MS = 180L", "private const val LEVELS_CLOSE_MS = 40L")

    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ThemeRes.kt"
    replace_once(rel, "            duration = 450", "            duration = 70")

    # Theme palette switch and recreated screen should not wait on a long wipe.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ThemeActivity.kt"
    theme_delay = "postDelayed({ ThemeRes.recreateFaded(this@ThemeActivity) }, 260)"
    theme_count = read(rel).count(theme_delay)
    if theme_count < 1:
        raise RuntimeError("Could not find the theme screen recreation delay")
    write(rel, read(rel).replace(theme_delay,
        "postDelayed({ ThemeRes.recreateFaded(this@ThemeActivity) }, 80)"))

    # Keep window and bottom-sheet animation duration in the same fast range.
    xml_changes = {
        "app/src/main/res/anim/sheet_in.xml": [
            ('android:duration="150"', 'android:duration="35"'),
            ('android:duration="280"', 'android:duration="55"'),
        ],
        "app/src/main/res/anim/sheet_out.xml": [
            ('android:duration="160"', 'android:duration="35"'),
        ],
        "app/src/main/res/anim/glass_open_enter.xml": [
            ('android:duration="240"', 'android:duration="40"'),
            ('android:duration="300"', 'android:duration="55"'),
        ],
        "app/src/main/res/anim/glass_open_exit.xml": [
            ('android:duration="220"', 'android:duration="35"'),
            ('android:duration="260"', 'android:duration="45"'),
        ],
        "app/src/main/res/anim/glass_close_enter.xml": [
            ('android:duration="220"', 'android:duration="35"'),
            ('android:duration="260"', 'android:duration="45"'),
        ],
        "app/src/main/res/anim/glass_close_exit.xml": [
            ('android:duration="180"', 'android:duration="35"'),
            ('android:duration="200"', 'android:duration="40"'),
        ],
        "app/src/main/res/animator/widget_press.xml": [
            ('android:duration="90"', 'android:duration="25"'),
            ('android:duration="220"', 'android:duration="45"'),
        ],
        "app/src/main/res/values/widget_anim.xml": [
            ('<integer name="widget_anim_ms">280</integer>', '<integer name="widget_anim_ms">55</integer>'),
        ],
    }
    for rel, changes in xml_changes.items():
        content = read(rel)
        for old, new in changes:
            count = content.count(old)
            if count < 1:
                raise RuntimeError(f"{rel}: expected animation setting {old}, found {count}")
            content = content.replace(old, new)
        write(rel, content)



    # ---------------- Single-screen Android Connect-style Airbuds UI ----------------
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    main = read(rel)

    # Existing installs migrate from the old dashboard to a system-adaptive Connect panel.
    replace_once(
        rel,
        "        ThemeRes.select(this)\n\n        super.onCreate(savedInstanceState)",
        """        val connectPrefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!connectPrefs.getBoolean("air7ConnectUiV1", false)) {
            connectPrefs.edit()
                .putBoolean("styleNothing", false)
                .putBoolean("styleGlass", false)
                .putBoolean("air7ConnectUiV1", true)
                .apply()
        }
        // Light mode uses White; dark mode uses the existing dark preset (OLED by default).
        PaletteStore.setAuto(this, true)
        ThemeRes.select(this)

        super.onCreate(savedInstanceState)"""
    )

    replace_once(
        rel,
        "        connText = findViewById<TextView>(R.id.connText)\n",
        "        connText = findViewById<TextView>(R.id.connText)\n        setupConnectUi()\n"
    )

    # Battery summary is compact in the Connect card; detailed rings stay hidden until expanded.
    replace_once(
        rel,
        """    private fun renderBattery(state: WidgetStateStore.State) {
        statusView.setState(
            state.leftBattery, state.caseBattery, state.rightBattery,
            state.leftStatus, state.rightStatus,
            state.chargingLeft, state.chargingCase, state.chargingRight
        )
    }""",
        """    private fun renderBattery(state: WidgetStateStore.State) {
        statusView.setState(
            state.leftBattery, state.caseBattery, state.rightBattery,
            state.leftStatus, state.rightStatus,
            state.chargingLeft, state.chargingCase, state.chargingRight
        )
        val batteryParts = buildList {
            if (state.leftBattery >= 0) add("L " + state.leftBattery + "%")
            if (state.rightBattery >= 0) add("R " + state.rightBattery + "%")
        }
        val status = if (state.connected) "Connected" else "Not connected"
        findViewById<TextView>(R.id.deviceStatus)?.text =
            (listOf(status) + batteryParts).joinToString(" · ")
    }"""
    )

    replace_once(
        rel,
        "        levelView.selected = level\n",
        "        levelView.selected = level\n" +
        "        paintConnectModes(mode)\n" +
        "        paintConnectLevels(mode)\n"
    )

    replace_once(
        rel,
        """        if (connectedUi == false) {
            ancView.selected = -1
            closeLevels(animate = false)
            return
        }""",
        """        if (connectedUi == false) {
            ancView.selected = -1
            closeLevels(animate = false)
            paintConnectModes("Off")
            paintConnectLevels("Off")
            return
        }"""
    )

    replace_once(
        rel,
        "    override fun onResume() {\n        super.onResume()\n",
        "    override fun onResume() {\n        super.onResume()\n        refreshBluetoothSwitch()\n"
    )

    replace_once(
        rel,
        "        if (AncModes.of(this) !== ancModes) { buildAnc(); renderAnc(activeAncMode) }",
        "        if (AncModes.of(this) !== ancModes) { buildAnc(); configureConnectLevelButtons(); renderAnc(activeAncMode) }"
    )

    replace_once(
        rel,
        "        SettingRowFactory.noiseCard(ancRow)\n",
        "        SettingRowFactory.noiseCard(ancRow)\n        applyConnectUiTheme()\n"
    )

    insert_at = "    private var levelsOpen = false"
    if main.count(insert_at) != 1:
        raise RuntimeError("Could not insert Connect UI helpers after buildAnc()")
    connect_helpers = '''    private var connectExpanded = true
    private var moreControlsExpanded = false

    private fun setupConnectUi() {
        findViewById<View>(R.id.ancSlot).visibility = View.GONE
        findViewById<View>(R.id.statusSlot).visibility = View.GONE
        findViewById<View>(R.id.moreControls).visibility = View.GONE

        findViewById<View>(R.id.bluetoothCard).setOnClickListener { openBluetoothPanel() }
        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            isClickable = false
            isFocusable = false
            isChecked = phoneBluetoothEnabled()
        }
        findViewById<View>(R.id.bluetoothSettingsButton).setOnClickListener {
            runCatching { startActivity(Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)) }
        }

        findViewById<View>(R.id.deviceExpand).setOnClickListener {
            connectExpanded = !connectExpanded
            findViewById<View>(R.id.connectContent).visibility =
                if (connectExpanded) View.VISIBLE else View.GONE
            findViewById<TextView>(R.id.deviceExpand).text = if (connectExpanded) "⌃" else "⌄"
        }

        findViewById<ImageButton>(R.id.modeAnc).setOnClickListener { onAncCircleTapped("ANC") }
        findViewById<ImageButton>(R.id.modeTransparency).setOnClickListener { onAncCircleTapped("Transparency") }
        findViewById<ImageButton>(R.id.modeOff).setOnClickListener { onAncCircleTapped("Off") }

        findViewById<TextView>(R.id.btnMore).setOnClickListener {
            moreControlsExpanded = !moreControlsExpanded
            findViewById<View>(R.id.moreControls).visibility =
                if (moreControlsExpanded) View.VISIBLE else View.GONE
            findViewById<TextView>(R.id.btnMore).text = if (moreControlsExpanded) "Less  ˅" else "More  ›"
        }

        configureConnectLevelButtons()
        refreshBluetoothSwitch()
        applyConnectUiTheme()
    }

    private fun configureConnectLevelButtons() {
        val options = listOf(
            Triple("ANC-Light", R.id.levelLow, R.id.levelBarLow),
            Triple("ANC-Medium", R.id.levelMid, R.id.levelBarMid),
            Triple("ANC-Deep", R.id.levelHigh, R.id.levelBarHigh),
            Triple(AncModes.SMART, R.id.levelAdaptive, R.id.levelBarAdaptive)
        )
        options.forEach { (mode, cellId, _) ->
            val cell = findViewById<View>(cellId) ?: return@forEach
            val supported = ancModes.supports(mode)
            cell.visibility = if (supported) View.VISIBLE else View.GONE
            cell.setOnClickListener { if (supported) selectAnc(mode) }
        }
    }

    private fun paintConnectModes(mode: String) {
        val p = ThemeRes.palette(this)
        val active = when (mode) {
            "Transparency" -> "transparency"
            "Off" -> "off"
            else -> "anc"
        }
        val selectedFill = if (p.isLight) android.graphics.Color.rgb(91, 91, 91)
            else android.graphics.Color.rgb(238, 238, 238)
        val idleFill = if (p.isLight) android.graphics.Color.rgb(231, 231, 231)
            else android.graphics.Color.rgb(55, 55, 55)
        val selectedIcon = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
        val idleIcon = if (p.isLight) android.graphics.Color.rgb(75, 75, 75)
            else android.graphics.Color.rgb(205, 205, 205)
        val modes = listOf(
            Triple("anc", R.id.modeAnc, R.id.modeLabelAnc),
            Triple("transparency", R.id.modeTransparency, R.id.modeLabelTransparency),
            Triple("off", R.id.modeOff, R.id.modeLabelOff)
        )
        modes.forEach { (key, buttonId, labelId) ->
            val selected = key == active
            val button = findViewById<ImageButton>(buttonId)
            button.background = ThemeRes.ripple(
                this,
                ThemeRes.card(this, 999f, if (selected) selectedFill else idleFill, true)
            )
            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }
        }
    }

    private fun paintConnectLevels(mode: String) {
        val p = ThemeRes.palette(this)
        val activeBar = if (p.isLight) android.graphics.Color.rgb(93, 93, 93)
            else android.graphics.Color.rgb(235, 235, 235)
        val idleBar = if (p.isLight) android.graphics.Color.rgb(224, 224, 224)
            else android.graphics.Color.rgb(63, 63, 63)
        val options = listOf(
            Triple("ANC-Light", R.id.levelBarLow, R.id.levelLabelLow),
            Triple("ANC-Medium", R.id.levelBarMid, R.id.levelLabelMid),
            Triple("ANC-Deep", R.id.levelBarHigh, R.id.levelLabelHigh),
            Triple(AncModes.SMART, R.id.levelBarAdaptive, R.id.levelLabelAdaptive)
        )
        options.forEach { (target, barId, labelId) ->
            val selected = mode == target
            val bar = findViewById<View>(barId)
            bar.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.RECTANGLE
                cornerRadius = ThemeRes.dp(this@MainActivity, 20f).toFloat()
                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }
        }
    }

    private fun phoneBluetoothEnabled(): Boolean = runCatching {
        val adapter = getSystemService(android.bluetooth.BluetoothManager::class.java)?.adapter
        adapter?.isEnabled == true
    }.getOrDefault(false)

    private fun refreshBluetoothSwitch() {
        val enabled = phoneBluetoothEnabled()
        findViewById<android.widget.Switch>(R.id.bluetoothSwitch)?.isChecked = enabled
        findViewById<TextView>(R.id.bluetoothStateText)?.text = if (enabled) "On" else "Off"
    }

    private fun openBluetoothPanel() {
        runCatching { startActivity(Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)) }
    }

    private fun applyConnectUiTheme() {
        val p = ThemeRes.palette(this)
        val connectCardFill = if (p.isLight) p.card else android.graphics.Color.rgb(30, 30, 32)
        findViewById<View>(R.id.bluetoothCard).background = ThemeRes.card(this, 25f, connectCardFill, true)
        batteryCard.background = ThemeRes.card(this, 25f, connectCardFill, true)
        connPill.background = ThemeRes.ripple(this, android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT))
        ancRow.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)
        findViewById<View>(R.id.connectDivider).setBackgroundColor(p.outline)
        findViewById<TextView>(R.id.connectTitle).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothLabel).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothStateText).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.deviceStatus).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.ancTitle).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothSettingsButton).setTextColor(p.text)
        findViewById<TextView>(R.id.deviceExpand).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.btnMore).setTextColor(p.textSecondary)
        findViewById<ImageView>(R.id.deviceIcon).setColorFilter(p.text)
        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            val states = arrayOf(intArrayOf(android.R.attr.state_checked), intArrayOf())
            val thumbChecked = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
            val thumbOff = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.LTGRAY
            val trackChecked = if (p.isLight) android.graphics.Color.BLACK else android.graphics.Color.WHITE
            val trackOff = if (p.isLight) android.graphics.Color.LTGRAY else android.graphics.Color.DKGRAY
            thumbTintList = android.content.res.ColorStateList(states, intArrayOf(thumbChecked, thumbOff))
            trackTintList = android.content.res.ColorStateList(states, intArrayOf(trackChecked, trackOff))
        }
        findViewById<View>(R.id.moreControls).background = ThemeRes.card(this, 20f, connectCardFill, true)
        findViewById<View>(R.id.featureList).background = ThemeRes.card(this, 20f, connectCardFill, true)
        paintConnectModes(activeAncMode)
        paintConnectLevels(activeAncMode)
        refreshBluetoothSwitch()
    }

'''
    main = main.replace(insert_at, connect_helpers + insert_at)
    write(rel, main)

    # The final screen is one Connect panel: Bluetooth, Airbuds battery/connection, ANC and
    # a More expansion for secondary Air7 features. No previous dashboard or Settings UI.
    write("app/src/main/res/layout/activity_main.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/mainLayout"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="?attr/appColorBg"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">

    <com.spizganed.quickbuds.ui.FadingScrollView
        android:id="@+id/mainScroll"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:fillViewport="true"
        android:scrollbars="none">

        <LinearLayout
            android:id="@+id/tiles"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:paddingBottom="20dp">

            <TextView
                android:id="@+id/connectTitle"
                android:layout_width="match_parent"
                android:layout_height="62dp"
                android:gravity="center"
                android:text="Connect"
                android:textColor="?attr/appColorTextPrimary"
                android:textSize="22sp"
                android:fontFamily="sans-serif-medium" />

            <LinearLayout
                android:id="@+id/bluetoothCard"
                android:layout_width="match_parent"
                android:layout_height="68dp"
                android:layout_marginTop="12dp"
                android:gravity="center_vertical"
                android:orientation="horizontal"
                android:paddingStart="20dp"
                android:paddingEnd="16dp"
                android:clickable="true"
                android:focusable="true">

                <TextView
                    android:id="@+id/bluetoothLabel"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Bluetooth"
                    android:textColor="?attr/appColorTextPrimary"
                    android:textSize="17sp"
                    android:fontFamily="sans-serif-medium" />

                <View
                    android:layout_width="1dp"
                    android:layout_height="30dp"
                    android:layout_marginEnd="18dp"
                    android:background="?attr/appColorOutline" />

                <TextView
                    android:id="@+id/bluetoothStateText"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginEnd="8dp"
                    android:text="On"
                    android:textColor="?attr/appColorTextSecondary"
                    android:textSize="12sp" />

                <Switch
                    android:id="@+id/bluetoothSwitch"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:clickable="false"
                    android:focusable="false" />
            </LinearLayout>

            <LinearLayout
                android:id="@+id/batteryCard"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="12dp"
                android:orientation="vertical"
                android:paddingStart="18dp"
                android:paddingEnd="18dp"
                android:paddingTop="14dp"
                android:paddingBottom="16dp">

                <LinearLayout
                    android:id="@+id/connPill"
                    android:layout_width="match_parent"
                    android:layout_height="68dp"
                    android:gravity="center_vertical"
                    android:orientation="horizontal"
                    android:clickable="true"
                    android:focusable="true">

                    <ImageView
                        android:id="@+id/deviceIcon"
                        android:layout_width="28dp"
                        android:layout_height="28dp"
                        android:layout_marginEnd="18dp"
                        android:src="@drawable/ic_bud_left"
                        android:contentDescription="@null" />

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:orientation="vertical">

                        <TextView
                            android:id="@+id/deviceNameText"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="@string/default_device_name"
                            android:textColor="?attr/appColorTextPrimary"
                            android:textSize="17sp"
                            android:fontFamily="sans-serif-medium"
                            android:singleLine="true"
                            android:ellipsize="end" />

                        <TextView
                            android:id="@+id/deviceStatus"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="3dp"
                            android:text="Not connected"
                            android:textColor="?attr/appColorTextSecondary"
                            android:textSize="13sp"
                            android:singleLine="true"
                            android:ellipsize="end" />
                    </LinearLayout>

                    <TextView
                        android:id="@+id/deviceExpand"
                        android:layout_width="40dp"
                        android:layout_height="48dp"
                        android:gravity="center"
                        android:text="⌃"
                        android:textColor="?attr/appColorTextSecondary"
                        android:textSize="24sp"
                        android:clickable="true"
                        android:focusable="true" />
                </LinearLayout>

                <ImageView
                    android:id="@+id/connDot"
                    android:layout_width="1dp"
                    android:layout_height="1dp"
                    android:visibility="gone"
                    android:contentDescription="@null" />

                <TextView
                    android:id="@+id/connText"
                    android:layout_width="1dp"
                    android:layout_height="1dp"
                    android:visibility="gone" />

                <FrameLayout
                    android:id="@+id/statusSlot"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:visibility="gone" />

                <LinearLayout
                    android:id="@+id/connectContent"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical">

                    <View
                        android:id="@+id/connectDivider"
                        android:layout_width="match_parent"
                        android:layout_height="1dp"
                        android:layout_marginTop="6dp"
                        android:layout_marginBottom="16dp" />

                    <LinearLayout
                        android:id="@+id/ancRow"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="38dp"
                            android:gravity="center_vertical"
                            android:orientation="horizontal">

                            <TextView
                                android:id="@+id/ancTitle"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:text="Noise Cancellation"
                                android:textColor="?attr/appColorTextPrimary"
                                android:textSize="16sp"
                                android:fontFamily="sans-serif-medium" />

                            <TextView
                                android:id="@+id/btnMore"
                                android:layout_width="wrap_content"
                                android:layout_height="match_parent"
                                android:gravity="center"
                                android:text="More  ›"
                                android:textColor="?attr/appColorTextSecondary"
                                android:textSize="14sp"
                                android:clickable="true"
                                android:focusable="true" />
                        </LinearLayout>

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="12dp"
                            android:orientation="horizontal"
                            android:gravity="center">

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <ImageButton
                                    android:id="@+id/modeAnc"
                                    android:layout_width="66dp"
                                    android:layout_height="66dp"
                                    android:padding="19dp"
                                    android:background="@android:color/transparent"
                                    android:src="@drawable/ic_mode_anc_medium"
                                    android:scaleType="fitCenter"
                                    android:contentDescription="Noise cancellation" />

                                <TextView
                                    android:id="@+id/modeLabelAnc"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="9dp"
                                    android:gravity="center"
                                    android:text="Noise Cancellation"
                                    android:textColor="?attr/appColorTextPrimary"
                                    android:textSize="12sp"
                                    android:fontFamily="sans-serif-medium" />
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <ImageButton
                                    android:id="@+id/modeTransparency"
                                    android:layout_width="66dp"
                                    android:layout_height="66dp"
                                    android:padding="19dp"
                                    android:background="@android:color/transparent"
                                    android:src="@drawable/ic_mode_transparency"
                                    android:scaleType="fitCenter"
                                    android:contentDescription="Transparency" />

                                <TextView
                                    android:id="@+id/modeLabelTransparency"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="9dp"
                                    android:gravity="center"
                                    android:text="Transparency"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <ImageButton
                                    android:id="@+id/modeOff"
                                    android:layout_width="66dp"
                                    android:layout_height="66dp"
                                    android:padding="19dp"
                                    android:background="@android:color/transparent"
                                    android:src="@drawable/ic_mode_off"
                                    android:scaleType="fitCenter"
                                    android:contentDescription="Off" />

                                <TextView
                                    android:id="@+id/modeLabelOff"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="9dp"
                                    android:gravity="center"
                                    android:text="Off"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/ancLevelsRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="32dp"
                            android:orientation="horizontal">

                            <LinearLayout
                                android:id="@+id/levelLow"
                                android:layout_width="0dp"
                                android:layout_height="56dp"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <View
                                    android:id="@+id/levelBarLow"
                                    android:layout_width="match_parent"
                                    android:layout_height="7dp"
                                    android:layout_marginHorizontal="4dp"
                                    android:background="@android:color/transparent" />
                                <TextView
                                    android:id="@+id/levelLabelLow"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center"
                                    android:text="Low"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelMid"
                                android:layout_width="0dp"
                                android:layout_height="56dp"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <View
                                    android:id="@+id/levelBarMid"
                                    android:layout_width="match_parent"
                                    android:layout_height="7dp"
                                    android:layout_marginHorizontal="4dp"
                                    android:background="@android:color/transparent" />
                                <TextView
                                    android:id="@+id/levelLabelMid"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center"
                                    android:text="Mid"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelHigh"
                                android:layout_width="0dp"
                                android:layout_height="56dp"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <View
                                    android:id="@+id/levelBarHigh"
                                    android:layout_width="match_parent"
                                    android:layout_height="7dp"
                                    android:layout_marginHorizontal="4dp"
                                    android:background="@android:color/transparent" />
                                <TextView
                                    android:id="@+id/levelLabelHigh"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center"
                                    android:text="High"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelAdaptive"
                                android:layout_width="0dp"
                                android:layout_height="56dp"
                                android:layout_weight="1"
                                android:gravity="center"
                                android:orientation="vertical">

                                <View
                                    android:id="@+id/levelBarAdaptive"
                                    android:layout_width="match_parent"
                                    android:layout_height="7dp"
                                    android:layout_marginHorizontal="4dp"
                                    android:background="@android:color/transparent" />
                                <TextView
                                    android:id="@+id/levelLabelAdaptive"
                                    android:layout_width="match_parent"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center"
                                    android:text="Adaptive"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>
                        </LinearLayout>

                        <FrameLayout
                            android:id="@+id/ancSlot"
                            android:layout_width="1dp"
                            android:layout_height="1dp"
                            android:visibility="gone" />
                    </LinearLayout>

                    <LinearLayout
                        android:id="@+id/moreControls"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:orientation="vertical"
                        android:padding="12dp"
                        android:visibility="gone">

                        <TextView
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:text="More controls"
                            android:textColor="?attr/appColorTextSecondary"
                            android:textSize="12sp"
                            android:fontFamily="sans-serif-medium" />

                        <LinearLayout
                            android:id="@+id/spatialCard"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="8dp"
                            android:orientation="vertical"
                            android:padding="8dp">

                            <LinearLayout
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:gravity="center_vertical"
                                android:orientation="horizontal">

                                <TextView
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:text="Spatial audio"
                                    android:textColor="?attr/appColorTextPrimary"
                                    android:textSize="15sp"
                                    android:fontFamily="sans-serif-medium" />

                                <TextView
                                    android:id="@+id/spatialStatus"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:text="Off"
                                    android:textColor="?attr/appColorTextSecondary"
                                    android:textSize="12sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="match_parent"
                                android:layout_height="42dp"
                                android:layout_marginTop="8dp"
                                android:orientation="horizontal">

                                <TextView
                                    android:id="@+id/spatialModeOn"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:gravity="center"
                                    android:text="On"
                                    android:textColor="?attr/appColorTextPrimary"
                                    android:textSize="12sp"
                                    android:clickable="true"
                                    android:focusable="true" />

                                <TextView
                                    android:id="@+id/spatialModeOff"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:layout_marginStart="8dp"
                                    android:gravity="center"
                                    android:text="Off"
                                    android:textColor="?attr/appColorTextPrimary"
                                    android:textSize="12sp"
                                    android:clickable="true"
                                    android:focusable="true" />
                            </LinearLayout>
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/featureList"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="8dp"
                            android:orientation="vertical" />
                    </LinearLayout>
                </LinearLayout>
            </LinearLayout>
        </LinearLayout>
    </com.spizganed.quickbuds.ui.FadingScrollView>

    <TextView
        android:id="@+id/bluetoothSettingsButton"
        android:layout_width="match_parent"
        android:layout_height="54dp"
        android:gravity="center"
        android:text="Bluetooth settings"
        android:textColor="?attr/appColorTextPrimary"
        android:textSize="15sp"
        android:fontFamily="sans-serif-medium"
        android:clickable="true"
        android:focusable="true" />

    <!-- Compatibility views for the original service hooks; no old dashboard controls are visible. -->
    <ImageButton android:id="@+id/btnModel" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />
    <ImageButton android:id="@+id/btnSettings" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />
    <ImageButton android:id="@+id/btnDevTools" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />
    <TextView android:id="@+id/btnEqualizer" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />
    <TextView android:id="@+id/btnControls" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />
    <TextView android:id="@+id/btnNoiseControl" android:layout_width="1dp" android:layout_height="1dp" android:visibility="gone" />

    <FrameLayout
        android:id="@+id/controlsPanel"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone">
        <TextView
            android:id="@+id/btnControlsBack"
            android:layout_width="1dp"
            android:layout_height="1dp" />
    </FrameLayout>

    <FrameLayout
        android:id="@+id/noiseSheet"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone">
        <View android:id="@+id/noiseScrim" android:layout_width="1dp" android:layout_height="1dp" />
        <TextView android:id="@+id/btnNoiseClose" android:layout_width="1dp" android:layout_height="1dp" />
        <TextView android:id="@+id/btnAdvancedNoise" android:layout_width="1dp" android:layout_height="1dp" />
    </FrameLayout>

    <FrameLayout
        android:id="@+id/updateCard"
        android:layout_width="1dp"
        android:layout_height="1dp"
        android:visibility="gone">
        <TextView android:id="@+id/updateVersion" android:layout_width="1dp" android:layout_height="1dp" />
        <TextView android:id="@+id/updateNow" android:layout_width="1dp" android:layout_height="1dp" />
        <TextView android:id="@+id/updateLater" android:layout_width="1dp" android:layout_height="1dp" />
    </FrameLayout>
</LinearLayout>
''')



    # ---------------- Connect UI: keep Bluetooth usable while disconnected ----------------
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"

    # Never hide the model name. It identifies the device even while its RFCOMM link is down.
    replace_once(
        rel,
        """        // INVISIBLE, not GONE: the battery tile keeps its height, so nothing jumps on connect.
        if (first || animatorScale() == 0f) {
            deviceNameText.visibility = if (connected) View.VISIBLE else View.INVISIBLE
            deviceNameText.alpha = 1f
        } else {
            deviceNameText.visibility = View.VISIBLE
            deviceNameText.animate().alpha(if (connected) 1f else 0f).setDuration(CARD_ANIM_MS)
                .withEndAction { if (!connected) deviceNameText.visibility = View.INVISIBLE }.start()
        }""",
        """        // The Connect card always identifies the Air7; connection state belongs in the subtitle.
        deviceNameText.visibility = View.VISIBLE
        deviceNameText.alpha = 1f"""
    )

    # The original home screen disabled every top-level tile when disconnected. That disabled
    # our Bluetooth settings row as well. Only audio controls are gated on the RFCOMM link.
    replace_once(
        rel,
        """        val alpha = if (connected) 1f else DISABLED_ALPHA
        for (i in 0 until tiles.childCount) {
            val tile = tiles.getChildAt(i)
            if (tile === batteryCard) continue
            setEnabledDeep(tile, connected)
            if (first || animatorScale() == 0f) tile.alpha = alpha
            else tile.animate().alpha(alpha).setDuration(CARD_ANIM_MS).start()
        }""",
        """        findViewById<View>(R.id.connectTitle).isEnabled = true
        findViewById<View>(R.id.connectTitle).alpha = 1f
        findViewById<View>(R.id.bluetoothCard).isEnabled = true
        findViewById<View>(R.id.bluetoothCard).alpha = 1f
        findViewById<View>(R.id.bluetoothSettingsButton).isEnabled = true
        findViewById<View>(R.id.bluetoothSettingsButton).alpha = 1f
        setEnabledDeep(findViewById(R.id.modeOptionsRow), connected)
        setEnabledDeep(findViewById(R.id.ancLevelsRow), connected)
        setEnabledDeep(featureList, connected)"""
    )

    # The device row is an explicit connect/disconnect action. If there is no paired Air7,
    # guide the user to pair it rather than silently sending a command to no device.
    replace_once(
        rel,
        """            } else toggleConnection(false)
        }

        applyThemeTints()""",
        """            } else connectAirbuds()
        }

        applyThemeTints()"""
    )

    connect_action = '''    private fun connectAirbuds() {
        if (!phoneBluetoothEnabled()) {
            findViewById<TextView>(R.id.deviceStatus).text = "Bluetooth is off · Tap Bluetooth above"
            openBluetoothPanel()
            return
        }
        if (!hasBluetoothPermissions()) {
            findViewById<TextView>(R.id.deviceStatus).text = "Allow Nearby devices permission to connect"
            checkPermissions()
            return
        }
        val pairedDevice = runCatching { BudsDevice.find(this) }.getOrNull()
        if (pairedDevice == null) {
            findViewById<TextView>(R.id.deviceStatus).text = "Not paired · Pair Airbuds in Bluetooth settings"
            Toast.makeText(this, "Pair realme Buds Air7 in Bluetooth settings, then return and tap this card.", Toast.LENGTH_LONG).show()
            openBluetoothPanel()
            return
        }
        findViewById<TextView>(R.id.deviceStatus).text = "Connecting…"
        toggleConnection(false)
    }

'''
    replace_once(
        rel,
        "    private fun toggleConnection(connected: Boolean) {",
        connect_action + "    private fun toggleConnection(connected: Boolean) {"
    )

    # A failed attempt returns to an actionable status rather than leaving the card stuck at
    # a hidden Connect/Connecting label inside the old header.
    replace_once(
        rel,
        """        connPill.postDelayed({
            if (lastConnShown == null) renderConnectionPill(WidgetStateStore.read(this).connected)
        }, 25_000)""",
        """        connPill.postDelayed({
            val current = WidgetStateStore.read(this)
            if (!current.connected) {
                findViewById<TextView>(R.id.deviceStatus).text = "Not connected · Tap to retry"
                renderConnectionPill(false)
            }
        }, 12_000)"""
    )

    # Paint the device summary and device pill after the old connection renderer runs.
    replace_once(
        rel,
        """    private fun renderWear(state: WidgetStateStore.State) {
        setConnectedUi(state.connected)
        // The header pill shows the same state, with its own transition.
        renderConnectionPill(state.connected, state.leftBattery >= 0 || state.caseBattery >= 0 || state.rightBattery >= 0)
    }""",
        """    private fun renderWear(state: WidgetStateStore.State) {
        setConnectedUi(state.connected)
        renderConnectionPill(state.connected, state.leftBattery >= 0 || state.caseBattery >= 0 || state.rightBattery >= 0)
        val levels = buildList {
            if (state.leftBattery >= 0) add("L " + state.leftBattery + "%")
            if (state.rightBattery >= 0) add("R " + state.rightBattery + "%")
        }
        val paired = runCatching { BudsDevice.find(this) != null }.getOrDefault(false)
        findViewById<TextView>(R.id.deviceStatus).text = when {
            state.connected -> (listOf("Connected") + levels).joinToString(" · ")
            paired -> "Not connected · Tap to connect"
            else -> "Not paired · Tap to pair"
        }
        styleConnectDeviceHeader()
    }"""
    )

    # A clean device pill surface, independent of old QuickBuds theme/ripple backgrounds.
    insert_style = '''    private fun styleConnectDeviceHeader() {
        val p = ThemeRes.palette(this)
        val fill = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.rgb(43, 43, 43)
        connPill.background = android.graphics.drawable.GradientDrawable().apply {
            shape = android.graphics.drawable.GradientDrawable.RECTANGLE
            cornerRadius = ThemeRes.dp(this@MainActivity, 999f).toFloat()
            setColor(fill)
        }
    }

'''
    replace_once(
        rel,
        "    private fun setupConnectUi() {",
        insert_style + "    private fun setupConnectUi() {"
    )

    # Use plain native GradientDrawables for circles, bars and surfaces. The former theme
    # wrapper produced transparent backgrounds in this app's runtime theme, causing the
    # missing circles and ANC bars shown in the user's screenshot.
    replace_once(
        rel,
        """        val active = when (mode) {
            "Transparency" -> "transparency"
            "Off" -> "off"
            else -> "anc"
        }""",
        """        val active = if (connectedUi != true) "" else when (mode) {
            "Transparency" -> "transparency"
            "Off" -> "off"
            else -> "anc"
        }"""
    )
    replace_once(
        rel,
        "            val selected = key == active",
        "            val selected = connectedUi == true && key == active"
    )
    replace_once(
        rel,
        """            button.background = ThemeRes.ripple(
                this,
                ThemeRes.card(this, 999f, if (selected) selectedFill else idleFill, true)
            )""",
        """            button.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (selected) selectedFill else idleFill)
            }"""
    )
    replace_once(
        rel,
        "            val selected = mode == target",
        "            val selected = connectedUi == true && mode == target"
    )

    # Replace the device surfaces with predictable light/dark fills and a neutral inner pill.
    replace_once(
        rel,
        """    private fun applyConnectUiTheme() {
        val p = ThemeRes.palette(this)
        val connectCardFill = if (p.isLight) p.card else android.graphics.Color.rgb(30, 30, 32)
        findViewById<View>(R.id.bluetoothCard).background = ThemeRes.card(this, 25f, connectCardFill, true)
        batteryCard.background = ThemeRes.card(this, 25f, connectCardFill, true)
        connPill.background = ThemeRes.ripple(this, android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT))""",
        """    private fun applyConnectUiTheme() {
        val p = ThemeRes.palette(this)
        val connectCardFill = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.rgb(25, 25, 25)
        findViewById<View>(R.id.bluetoothCard).background = connectSurface(connectCardFill, 25f)
        batteryCard.background = connectSurface(connectCardFill, 25f)
        styleConnectDeviceHeader()"""
    )

    # Shared native rounded-rectangle surface. Keeping it independent from ThemeRes avoids
    # old palette-specific states leaking an olive tint into the device pill.
    replace_once(
        rel,
        "    private fun styleConnectDeviceHeader() {",
        """    private fun connectSurface(fill: Int, radiusDp: Float): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply {
            shape = android.graphics.drawable.GradientDrawable.RECTANGLE
            cornerRadius = ThemeRes.dp(this@MainActivity, radiusDp).toFloat()
            setColor(fill)
        }

    private fun styleConnectDeviceHeader() {"""
    )

    # Make the four ANC bars visible in both themes and only highlight a bar when connected.
    # Existing level cells remain Air7-profile-gated by configureConnectLevelButtons().
    replace_once(
        rel,
        "    private fun openBluetoothPanel() {",
        """    private fun openBluetoothPanel() {"""
    )

    # Add an id to the three-button row so disconnected state can disable writes without
    # disabling Bluetooth settings, the device connect row or the More link.
    rel = "app/src/main/res/layout/activity_main.xml"
    layout = read(rel)
    old_row = """                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="12dp"
                            android:orientation="horizontal"
                            android:gravity="center">"""
    new_row = """                        <LinearLayout
                            android:id="@+id/modeOptionsRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="12dp"
                            android:orientation="horizontal"
                            android:gravity="center">"""
    if layout.count(old_row) != 1:
        raise RuntimeError("Could not identify the Connect mode-buttons row")
    write(rel, layout.replace(old_row, new_row))



    # ---------------- Final Connect interaction pass ----------------
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"

    # Move custom event wiring after initial state rendering and legacy theme setup.
    replace_once(
        rel,
        "        renderWear(initial)\n        WidgetStateStore.addListener(storeListener)\n\n        checkPermissions()",
        "        renderWear(initial)\n        WidgetStateStore.addListener(storeListener)\n        setupConnectUi()\n\n        checkPermissions()"
    )

    # Do not globally disable the screen's primary controls while disconnected.
    replace_once(
        rel,
        """        setEnabledDeep(findViewById(R.id.modeOptionsRow), connected)
        setEnabledDeep(findViewById(R.id.ancLevelsRow), connected)
        setEnabledDeep(featureList, connected)""",
        """        setEnabledDeep(findViewById(R.id.modeOptionsRow), true)
        setEnabledDeep(findViewById(R.id.ancLevelsRow), true)
        setEnabledDeep(featureList, true)
        findViewById<View>(R.id.modeOptionsRow).alpha = 1f
        findViewById<View>(R.id.ancLevelsRow).alpha = 1f
        featureList.alpha = 1f"""
    )

    # Queue an ANC selection during reconnection and apply it once the store reports a live link.
    replace_once(
        rel,
        "    private var connectExpanded = true\n",
        "    private var connectExpanded = true\n    private var pendingConnectAction: (() -> Unit)? = null\n"
    )
    replace_once(
        rel,
        "        activeAncMode = state.shownAnc\n        gameModeOn = state.gameMode",
        """        activeAncMode = state.shownAnc
        gameModeOn = state.gameMode
        if (state.connected && pendingConnectAction != null) {
            val pending = pendingConnectAction
            pendingConnectAction = null
            mainLayout.post { if (::manager.isInitialized && manager.isConnected()) pending?.invoke() }
        }"""
    )
    replace_once(
        rel,
        "    private fun connectAirbuds() {",
        """    private fun runWhenConnected(action: () -> Unit) {
        if (::manager.isInitialized && manager.isConnected()) {
            action()
        } else {
            pendingConnectAction = action
            connectAirbuds()
        }
    }

    private fun connectAirbuds() {"""
    )

    # Re-apply every visible click target after the inherited activity has finished initialising.
    replace_once(
        rel,
        """    private fun setupConnectUi() {
        findViewById<View>(R.id.ancSlot).visibility = View.GONE""",
        """    private fun setupConnectUi() {
        connPill.isEnabled = true
        connPill.isClickable = true
        connPill.setOnClickListener { connectAirbuds() }
        findViewById<View>(R.id.ancSlot).visibility = View.GONE"""
    )
    replace_once(
        rel,
        """        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            isClickable = false
            isFocusable = false
            isChecked = phoneBluetoothEnabled()
        }""",
        """        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            isClickable = true
            isFocusable = true
            isChecked = phoneBluetoothEnabled()
            setOnClickListener { openBluetoothPanel() }
        }"""
    )
    replace_once(
        rel,
        """        findViewById<ImageButton>(R.id.modeAnc).setOnClickListener { onAncCircleTapped("ANC") }
        findViewById<ImageButton>(R.id.modeTransparency).setOnClickListener { onAncCircleTapped("Transparency") }
        findViewById<ImageButton>(R.id.modeOff).setOnClickListener { onAncCircleTapped("Off") }""",
        """        findViewById<ImageButton>(R.id.modeAnc).setOnClickListener { runWhenConnected { onAncCircleTapped("ANC") } }
        findViewById<ImageButton>(R.id.modeTransparency).setOnClickListener { runWhenConnected { onAncCircleTapped("Transparency") } }
        findViewById<ImageButton>(R.id.modeOff).setOnClickListener { runWhenConnected { onAncCircleTapped("Off") } }"""
    )
    replace_once(
        rel,
        "            cell.setOnClickListener { if (supported) selectAnc(mode) }",
        """            cell.isEnabled = true
            cell.isClickable = true
            cell.alpha = 1f
            cell.setOnClickListener {
                if (supported) runWhenConnected { selectAnc(mode) }
                else Toast.makeText(this, "Unsupported ANC level", Toast.LENGTH_SHORT).show()
            }"""
    )
    replace_once(
        rel,
        """        findViewById<TextView>(R.id.deviceStatus).text = "Connecting…"
        toggleConnection(false)""",
        """        findViewById<TextView>(R.id.deviceStatus).text = "Connecting…"
        if (!isBound) startAndBindServiceIfPermitted() else toggleConnection(false)"""
    )
    # The Android Bluetooth switch is a settings shortcut, not a fake app-managed radio toggle.


    # Tapping an already connected device row disconnects; otherwise it starts/retries connection.
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"
    replace_once(
        rel,
        "        connPill.setOnClickListener { connectAirbuds() }",
        """        connPill.setOnClickListener {
            if (WidgetStateStore.read(this).connected) toggleConnection(true) else connectAirbuds()
        }"""
    )

    # Apply Samsung One UI + Sony OLED hybrid UI with official realme Buds Air7 renders
    import sys as _sys
    _air7_dir = str(Path(__file__).resolve().parent)
    if _air7_dir not in _sys.path:
        _sys.path.insert(0, _air7_dir)
    import samsung_oled_ui
    samsung_oled_ui.apply(root)

    print("Air7 pruning complete: OPPO/realme driver retained; Soundcore/Samsung paths removed from Android runtime build.")
    print("R8 minification/resource shrinking enabled; Rust JNI methods are explicitly kept.")


if __name__ == "__main__":
    main()

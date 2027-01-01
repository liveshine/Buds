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
            Triple("Off", R.string.anc_seg_off, R.drawable.ic_noise_off),
            Triple("Adaptive", R.string.anc_seg_adapt, R.drawable.ic_adaptive)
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

    print("Air7 pruning complete: OPPO/realme driver retained; Soundcore/Samsung paths removed from Android runtime build.")
    print("R8 minification/resource shrinking enabled; Rust JNI methods are explicitly kept.")


if __name__ == "__main__":
    main()

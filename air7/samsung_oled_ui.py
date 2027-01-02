"""Apply the Samsung One UI + Sony OLED realme Buds Air7 mobile layout.

Replaces the inherited single-screen Connect XML with a pure-OLED dark
companion screen featuring:
- Official transparent realme Buds Air7 studio renders (pair, L, R, open/closed case)
- Floating buds hero card with live L / CASE / R battery bars and status
- Samsung One UI 3-node connected Noise Controls rail + real 4-level ANC strength
- Compact Equalizer card (launches EqActivity)
- Side-by-side Sony-inspired Left/Right Touch Control cards (launch GestureActivity)
- Clean Air7-only utilities (Game Mode, Spatial Audio, Dual Connection, Find Buds,
  Fit Test, Golden Sound, Wear Detection, Codec) — no fake music player or unused clutter
"""

from pathlib import Path
import shutil


def _write(root: Path, rel: str, content: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def _replace_once(root: Path, rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count != 1:
        raise RuntimeError(f"{rel}: expected 1 match for patch block, found {count}:\n{old[:140]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


def apply(root: Path) -> None:
    assets_dir = Path(__file__).resolve().parent / "assets"
    drawable_nodpi = root / "app/src/main/res/drawable-nodpi"
    drawable_nodpi.mkdir(parents=True, exist_ok=True)

    for name in (
        "buds_air7_pair.png",
        "buds_air7_left.png",
        "buds_air7_right.png",
        "buds_air7_case_open.png",
        "buds_air7_case_closed.png",
    ):
        src = assets_dir / name
        if not src.exists():
            raise FileNotFoundError(f"Missing required Air7 render asset: {src}")
        shutil.copy2(src, drawable_nodpi / name)

    # Clean OLED dark card & badge drawables
    _write(
        root,
        "app/src/main/res/drawable/air7_oled_card.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#161618" />
    <corners android:radius="24dp" />
    <stroke android:width="1dp" android:color="#242428" />
</shape>
""",
    )

    _write(
        root,
        "app/src/main/res/drawable/air7_oled_pill.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#1D1D20" />
    <corners android:radius="999dp" />
    <stroke android:width="1dp" android:color="#2D2D32" />
</shape>
""",
    )

    _write(
        root,
        "app/src/main/res/drawable/air7_badge_left.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="oval">
    <solid android:color="#4A4A4F" />
</shape>
""",
    )

    _write(
        root,
        "app/src/main/res/drawable/air7_badge_right.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="oval">
    <solid android:color="#D93025" />
</shape>
""",
    )

    _write(
        root,
        "app/src/main/res/drawable/air7_badge_case.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#26262A" />
    <corners android:radius="999dp" />
    <stroke android:width="1dp" android:color="#3A3A40" />
</shape>
""",
    )

    _write(
        root,
        "app/src/main/res/drawable/air7_eq_dial_ring.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <shape android:shape="oval">
            <solid android:color="#0C0C0E" />
            <stroke android:width="2dp" android:color="#2C2C32" />
        </shape>
    </item>
    <item
        android:top="10dp"
        android:bottom="10dp"
        android:left="10dp"
        android:right="10dp">
        <shape android:shape="oval">
            <solid android:color="#19191C" />
            <stroke android:width="1.5dp" android:color="#2D82FF" />
        </shape>
    </item>
</layer-list>
""",
    )

    # Full native Android layout preserving every view ID expected by MainActivity.kt
    _write(
        root,
        "app/src/main/res/layout/activity_main.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000">

    <LinearLayout
        android:id="@+id/mainLayout"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical"
        android:background="#000000">

        <!-- Compact One UI App Bar -->
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:orientation="horizontal"
            android:gravity="center_vertical"
            android:paddingStart="16dp"
            android:paddingEnd="12dp">

            <TextView
                android:id="@+id/connectTitle"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="AirBuds 7"
                android:textColor="#FFFFFF"
                android:textSize="20sp"
                android:fontFamily="sans-serif-medium"
                android:singleLine="true"
                android:ellipsize="end" />

            <ImageButton
                android:id="@+id/btnModel"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:background="@android:color/transparent"
                android:visibility="gone"
                android:contentDescription="Model" />

            <ImageButton
                android:id="@+id/btnDevTools"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:background="@android:color/transparent"
                android:visibility="gone"
                android:contentDescription="Developer tools" />

            <LinearLayout
                android:id="@+id/connPill"
                android:layout_width="wrap_content"
                android:layout_height="34dp"
                android:layout_marginEnd="6dp"
                android:background="@drawable/air7_oled_pill"
                android:gravity="center_vertical"
                android:orientation="horizontal"
                android:paddingStart="12dp"
                android:paddingEnd="12dp"
                android:clickable="true"
                android:focusable="true">

                <ImageView
                    android:id="@+id/connDot"
                    android:layout_width="7dp"
                    android:layout_height="7dp"
                    android:layout_marginEnd="7dp"
                    android:contentDescription="@null" />

                <TextView
                    android:id="@+id/connText"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="Connect"
                    android:textColor="#F5F5F7"
                    android:textSize="12sp"
                    android:fontFamily="sans-serif-medium"
                    android:singleLine="true" />
            </LinearLayout>

            <ImageButton
                android:id="@+id/btnSettings"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:background="@android:color/transparent"
                android:src="@drawable/ic_settings_cog"
                android:tint="#E5E5EA"
                android:contentDescription="Settings" />
        </LinearLayout>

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
                android:paddingStart="16dp"
                android:paddingEnd="16dp"
                android:paddingBottom="28dp">

                <!-- Update Available Card (Buds-only GitHub Releases) -->
                <LinearLayout
                    android:id="@+id/updateCard"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="4dp"
                    android:layout_marginBottom="10dp"
                    android:background="@drawable/air7_oled_card"
                    android:orientation="vertical"
                    android:padding="16dp"
                    android:visibility="gone">

                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:text="Update available"
                        android:textColor="#FFFFFF"
                        android:textSize="15sp"
                        android:fontFamily="sans-serif-medium" />

                    <TextView
                        android:id="@+id/updateVersion"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="2dp"
                        android:textColor="#9A9AA0"
                        android:textSize="12sp" />

                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="12dp"
                        android:orientation="horizontal">

                        <TextView
                            android:id="@+id/updateNow"
                            android:layout_width="wrap_content"
                            android:layout_height="36dp"
                            android:background="@drawable/air7_oled_pill"
                            android:gravity="center"
                            android:paddingStart="16dp"
                            android:paddingEnd="16dp"
                            android:text="Update now"
                            android:textColor="#FFFFFF"
                            android:textSize="12sp"
                            android:fontFamily="sans-serif-medium" />

                        <TextView
                            android:id="@+id/updateLater"
                            android:layout_width="wrap_content"
                            android:layout_height="36dp"
                            android:layout_marginStart="8dp"
                            android:gravity="center"
                            android:paddingStart="14dp"
                            android:paddingEnd="14dp"
                            android:text="Later"
                            android:textColor="#8E8E93"
                            android:textSize="12sp" />
                    </LinearLayout>
                </LinearLayout>

                <!-- Samsung One UI Hero Card with floating real realme Buds Air7 pair -->
                <FrameLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="4dp">

                    <LinearLayout
                        android:id="@+id/batteryCard"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="48dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical"
                        android:gravity="center_horizontal"
                        android:paddingStart="18dp"
                        android:paddingEnd="18dp"
                        android:paddingTop="86dp"
                        android:paddingBottom="18dp">

                        <TextView
                            android:id="@+id/deviceNameText"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="realme Buds Air7"
                            android:textColor="#FFFFFF"
                            android:textSize="18sp"
                            android:fontFamily="sans-serif-medium" />

                        <TextView
                            android:id="@+id/deviceStatus"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="3dp"
                            android:text="Not connected"
                            android:textColor="#8E8E93"
                            android:textSize="12sp" />

                        <!-- Hidden compatibility icon & expand toggle -->
                        <ImageView
                            android:id="@+id/deviceIcon"
                            android:layout_width="0dp"
                            android:layout_height="0dp"
                            android:visibility="gone"
                            android:contentDescription="@null" />

                        <TextView
                            android:id="@+id/deviceExpand"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:visibility="gone"
                            android:text="⌃" />

                        <View
                            android:id="@+id/connectDivider"
                            android:layout_width="match_parent"
                            android:layout_height="1dp"
                            android:layout_marginTop="14dp"
                            android:background="#26262A" />

                        <!-- Compact battery summary bars (L / CASE / R) -->
                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="14dp"
                            android:orientation="horizontal">

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingEnd="6dp">

                                <View
                                    android:id="@+id/air7BarLeft"
                                    android:layout_width="match_parent"
                                    android:layout_height="3dp"
                                    android:background="#16C75E" />

                                <LinearLayout
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center_vertical"
                                    android:orientation="horizontal">

                                    <TextView
                                        android:layout_width="18dp"
                                        android:layout_height="18dp"
                                        android:background="@drawable/air7_badge_left"
                                        android:gravity="center"
                                        android:text="L"
                                        android:textColor="#FFFFFF"
                                        android:textSize="10sp"
                                        android:fontFamily="sans-serif-medium" />

                                    <TextView
                                        android:id="@+id/air7PctLeft"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginStart="6dp"
                                        android:text="—"
                                        android:textColor="#F5F5F7"
                                        android:textSize="13sp"
                                        android:fontFamily="sans-serif-medium" />
                                </LinearLayout>
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingStart="4dp"
                                android:paddingEnd="4dp">

                                <View
                                    android:id="@+id/air7BarCase"
                                    android:layout_width="match_parent"
                                    android:layout_height="3dp"
                                    android:background="#3A3A40" />

                                <LinearLayout
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center_vertical"
                                    android:orientation="horizontal">

                                    <TextView
                                        android:layout_width="wrap_content"
                                        android:layout_height="18dp"
                                        android:background="@drawable/air7_badge_case"
                                        android:gravity="center"
                                        android:paddingStart="6dp"
                                        android:paddingEnd="6dp"
                                        android:text="CASE"
                                        android:textColor="#E5E5EA"
                                        android:textSize="9sp"
                                        android:fontFamily="sans-serif-medium" />

                                    <TextView
                                        android:id="@+id/air7PctCase"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginStart="5dp"
                                        android:text="—"
                                        android:textColor="#F5F5F7"
                                        android:textSize="13sp"
                                        android:fontFamily="sans-serif-medium" />
                                </LinearLayout>
                            </LinearLayout>

                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingStart="6dp">

                                <View
                                    android:id="@+id/air7BarRight"
                                    android:layout_width="match_parent"
                                    android:layout_height="3dp"
                                    android:background="#16C75E" />

                                <LinearLayout
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="7dp"
                                    android:gravity="center_vertical"
                                    android:orientation="horizontal">

                                    <TextView
                                        android:layout_width="18dp"
                                        android:layout_height="18dp"
                                        android:background="@drawable/air7_badge_right"
                                        android:gravity="center"
                                        android:text="R"
                                        android:textColor="#FFFFFF"
                                        android:textSize="10sp"
                                        android:fontFamily="sans-serif-medium" />

                                    <TextView
                                        android:id="@+id/air7PctRight"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginStart="6dp"
                                        android:text="—"
                                        android:textColor="#F5F5F7"
                                        android:textSize="13sp"
                                        android:fontFamily="sans-serif-medium" />
                                </LinearLayout>
                            </LinearLayout>
                        </LinearLayout>

                        <!-- Preserved detailed status ring slot (collapsed by default) -->
                        <FrameLayout
                            android:id="@+id/statusSlot"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:visibility="gone" />
                    </LinearLayout>

                    <!-- Floating actual realme Buds Air7 pair render overlapping top edge -->
                    <ImageView
                        android:layout_width="196dp"
                        android:layout_height="120dp"
                        android:layout_gravity="top|center_horizontal"
                        android:src="@drawable/buds_air7_pair"
                        android:scaleType="fitCenter"
                        android:contentDescription="realme Buds Air7" />
                </FrameLayout>

                <!-- Samsung One UI Noise Controls Card (3-node connected rail + real 4-level ANC) -->
                <LinearLayout
                    android:id="@+id/connectContent"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="12dp"
                    android:background="@drawable/air7_oled_card"
                    android:orientation="vertical"
                    android:padding="18dp">

                    <LinearLayout
                        android:id="@+id/ancRow"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:orientation="horizontal">

                            <TextView
                                android:id="@+id/ancTitle"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:text="Noise Controls"
                                android:textColor="#FFFFFF"
                                android:textSize="15sp"
                                android:fontFamily="sans-serif-medium" />

                            <ImageView
                                android:layout_width="18dp"
                                android:layout_height="18dp"
                                android:src="@drawable/ic_anc"
                                android:tint="#8E8E93"
                                android:contentDescription="@null" />
                        </LinearLayout>

                        <!-- Preserved legacy ANC view slot (hidden) -->
                        <FrameLayout
                            android:id="@+id/ancSlot"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:visibility="gone" />

                        <!-- Connected 3-node mode rail -->
                        <FrameLayout
                            android:id="@+id/modeOptionsRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="18dp">

                            <View
                                android:layout_width="match_parent"
                                android:layout_height="1.5dp"
                                android:layout_marginStart="48dp"
                                android:layout_marginEnd="48dp"
                                android:layout_marginTop="23dp"
                                android:background="#333338" />

                            <LinearLayout
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:orientation="horizontal">

                                <LinearLayout
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:gravity="center_horizontal"
                                    android:orientation="vertical">

                                    <ImageButton
                                        android:id="@+id/modeAnc"
                                        android:layout_width="48dp"
                                        android:layout_height="48dp"
                                        android:src="@drawable/ic_anc"
                                        android:scaleType="centerInside"
                                        android:padding="12dp"
                                        android:contentDescription="Active Noise Canceling" />

                                    <TextView
                                        android:id="@+id/modeLabelAnc"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:gravity="center"
                                        android:text="Noise\nCanceling"
                                        android:textColor="#FFFFFF"
                                        android:textSize="11sp" />
                                </LinearLayout>

                                <LinearLayout
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:gravity="center_horizontal"
                                    android:orientation="vertical">

                                    <ImageButton
                                        android:id="@+id/modeOff"
                                        android:layout_width="48dp"
                                        android:layout_height="48dp"
                                        android:src="@drawable/ic_mode_off"
                                        android:scaleType="centerInside"
                                        android:padding="12dp"
                                        android:contentDescription="Off" />

                                    <TextView
                                        android:id="@+id/modeLabelOff"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:text="Off"
                                        android:textColor="#8E8E93"
                                        android:textSize="11sp" />
                                </LinearLayout>

                                <LinearLayout
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:gravity="center_horizontal"
                                    android:orientation="vertical">

                                    <ImageButton
                                        android:id="@+id/modeTransparency"
                                        android:layout_width="48dp"
                                        android:layout_height="48dp"
                                        android:src="@drawable/ic_transparency"
                                        android:scaleType="centerInside"
                                        android:padding="12dp"
                                        android:contentDescription="Transparency" />

                                    <TextView
                                        android:id="@+id/modeLabelTransparency"
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:gravity="center"
                                        android:text="Ambient\nSound"
                                        android:textColor="#8E8E93"
                                        android:textSize="11sp" />
                                </LinearLayout>
                            </LinearLayout>
                        </FrameLayout>

                        <!-- 4-level real Air7 ANC strength bar -->
                        <LinearLayout
                            android:id="@+id/ancLevelsRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="16dp"
                            android:orientation="horizontal">

                            <LinearLayout
                                android:id="@+id/levelLow"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingEnd="3dp"
                                android:clickable="true"
                                android:focusable="true">

                                <View
                                    android:id="@+id/levelBarLow"
                                    android:layout_width="match_parent"
                                    android:layout_height="34dp" />

                                <TextView
                                    android:id="@+id/levelLabelLow"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="5dp"
                                    android:text="Mild"
                                    android:textColor="#8E8E93"
                                    android:textSize="11sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelMid"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingStart="3dp"
                                android:paddingEnd="3dp"
                                android:clickable="true"
                                android:focusable="true">

                                <View
                                    android:id="@+id/levelBarMid"
                                    android:layout_width="match_parent"
                                    android:layout_height="34dp" />

                                <TextView
                                    android:id="@+id/levelLabelMid"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="5dp"
                                    android:text="Moderate"
                                    android:textColor="#8E8E93"
                                    android:textSize="11sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelHigh"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingStart="3dp"
                                android:paddingEnd="3dp"
                                android:clickable="true"
                                android:focusable="true">

                                <View
                                    android:id="@+id/levelBarHigh"
                                    android:layout_width="match_parent"
                                    android:layout_height="34dp" />

                                <TextView
                                    android:id="@+id/levelLabelHigh"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="5dp"
                                    android:text="Deep"
                                    android:textColor="#8E8E93"
                                    android:textSize="11sp" />
                            </LinearLayout>

                            <LinearLayout
                                android:id="@+id/levelAdaptive"
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:gravity="center_horizontal"
                                android:orientation="vertical"
                                android:paddingStart="3dp"
                                android:clickable="true"
                                android:focusable="true">

                                <View
                                    android:id="@+id/levelBarAdaptive"
                                    android:layout_width="match_parent"
                                    android:layout_height="34dp" />

                                <TextView
                                    android:id="@+id/levelLabelAdaptive"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:layout_marginTop="5dp"
                                    android:text="Auto"
                                    android:textColor="#8E8E93"
                                    android:textSize="11sp" />
                            </LinearLayout>
                        </LinearLayout>
                    </LinearLayout>
                </LinearLayout>

                <!-- Samsung-inspired Equalizer Dial Card (opens real EqActivity) -->
                <LinearLayout
                    android:id="@+id/btnEqualizer"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="12dp"
                    android:background="@drawable/air7_oled_card"
                    android:gravity="center_vertical"
                    android:orientation="horizontal"
                    android:paddingStart="18dp"
                    android:paddingEnd="18dp"
                    android:paddingTop="16dp"
                    android:paddingBottom="16dp"
                    android:clickable="true"
                    android:focusable="true">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:orientation="vertical">

                        <TextView
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="Equalizer"
                            android:textColor="#FFFFFF"
                            android:textSize="15sp"
                            android:fontFamily="sans-serif-medium" />

                        <TextView
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="3dp"
                            android:text="Presets, custom curve &amp; bass boost"
                            android:textColor="#8E8E93"
                            android:textSize="12sp" />
                    </LinearLayout>

                    <FrameLayout
                        android:layout_width="54dp"
                        android:layout_height="54dp"
                        android:background="@drawable/air7_eq_dial_ring">

                        <ImageView
                            android:layout_width="22dp"
                            android:layout_height="22dp"
                            android:layout_gravity="center"
                            android:src="@drawable/ic_equalizer"
                            android:tint="#FFFFFF"
                            android:contentDescription="@null" />
                    </FrameLayout>
                </LinearLayout>

                <!-- Sony OLED-inspired Touch Sensor L/R Cards (actual cropped Air7 renders) -->
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="18dp"
                    android:layout_marginStart="4dp"
                    android:text="Touch Sensor Function"
                    android:textColor="#FFFFFF"
                    android:textSize="15sp"
                    android:fontFamily="sans-serif-medium" />

                <LinearLayout
                    android:id="@+id/btnControls"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="10dp"
                    android:orientation="horizontal"
                    android:clickable="true"
                    android:focusable="true">

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginEnd="6dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical"
                        android:gravity="center_horizontal"
                        android:padding="14dp">

                        <TextView
                            android:layout_width="24dp"
                            android:layout_height="24dp"
                            android:layout_gravity="start"
                            android:background="@drawable/air7_badge_left"
                            android:gravity="center"
                            android:text="L"
                            android:textColor="#FFFFFF"
                            android:textSize="11sp"
                            android:fontFamily="sans-serif-medium" />

                        <ImageView
                            android:layout_width="86dp"
                            android:layout_height="96dp"
                            android:layout_marginTop="4dp"
                            android:src="@drawable/buds_air7_left"
                            android:scaleType="fitCenter"
                            android:contentDescription="Left realme Buds Air7" />

                        <TextView
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="8dp"
                            android:text="Left Earbud"
                            android:textColor="#E5E5EA"
                            android:textSize="13sp"
                            android:fontFamily="sans-serif-medium" />
                    </LinearLayout>

                    <LinearLayout
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:layout_marginStart="6dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical"
                        android:gravity="center_horizontal"
                        android:padding="14dp">

                        <TextView
                            android:layout_width="24dp"
                            android:layout_height="24dp"
                            android:layout_gravity="start"
                            android:background="@drawable/air7_badge_right"
                            android:gravity="center"
                            android:text="R"
                            android:textColor="#FFFFFF"
                            android:textSize="11sp"
                            android:fontFamily="sans-serif-medium" />

                        <ImageView
                            android:layout_width="86dp"
                            android:layout_height="96dp"
                            android:layout_marginTop="4dp"
                            android:src="@drawable/buds_air7_right"
                            android:scaleType="fitCenter"
                            android:contentDescription="Right realme Buds Air7" />

                        <TextView
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="8dp"
                            android:text="Right Earbud"
                            android:textColor="#E5E5EA"
                            android:textSize="13sp"
                            android:fontFamily="sans-serif-medium" />
                    </LinearLayout>
                </LinearLayout>

                <!-- Real Air7 Features List (built dynamically from Air7 profile by MainActivity) -->
                <LinearLayout
                    android:id="@+id/featureList"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="14dp"
                    android:background="@drawable/air7_oled_card"
                    android:orientation="vertical"
                    android:paddingTop="6dp"
                    android:paddingBottom="6dp" />

                <!-- Bluetooth Quick Card -->
                <LinearLayout
                    android:id="@+id/bluetoothCard"
                    android:layout_width="match_parent"
                    android:layout_height="60dp"
                    android:layout_marginTop="12dp"
                    android:background="@drawable/air7_oled_card"
                    android:gravity="center_vertical"
                    android:orientation="horizontal"
                    android:paddingStart="18dp"
                    android:paddingEnd="16dp"
                    android:clickable="true"
                    android:focusable="true">

                    <TextView
                        android:id="@+id/bluetoothLabel"
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:text="Bluetooth Settings"
                        android:textColor="#FFFFFF"
                        android:textSize="14sp"
                        android:fontFamily="sans-serif-medium" />

                    <TextView
                        android:id="@+id/bluetoothStateText"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:layout_marginEnd="8dp"
                        android:text="On"
                        android:textColor="#8E8E93"
                        android:textSize="12sp" />

                    <Switch
                        android:id="@+id/bluetoothSwitch"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:clickable="true"
                        android:focusable="true" />
                </LinearLayout>

                <!-- Expandable More / Case View -->
                <TextView
                    android:id="@+id/btnMore"
                    android:layout_width="match_parent"
                    android:layout_height="44dp"
                    android:layout_marginTop="8dp"
                    android:gravity="center"
                    android:text="Charging Case &amp; Details  ›"
                    android:textColor="#8E8E93"
                    android:textSize="13sp"
                    android:clickable="true"
                    android:focusable="true" />

                <LinearLayout
                    android:id="@+id/moreControls"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="6dp"
                    android:background="@drawable/air7_oled_card"
                    android:orientation="vertical"
                    android:gravity="center_horizontal"
                    android:padding="18dp"
                    android:visibility="gone">

                    <ImageView
                        android:layout_width="170dp"
                        android:layout_height="190dp"
                        android:src="@drawable/buds_air7_case_open"
                        android:scaleType="fitCenter"
                        android:contentDescription="realme Buds Air7 open charging case" />

                    <ImageView
                        android:layout_width="150dp"
                        android:layout_height="56dp"
                        android:layout_marginTop="6dp"
                        android:src="@drawable/buds_air7_case_closed"
                        android:scaleType="fitCenter"
                        android:contentDescription="realme Buds Air7 Hi-Res Audio case" />

                    <TextView
                        android:id="@+id/bluetoothSettingsButton"
                        android:layout_width="match_parent"
                        android:layout_height="42dp"
                        android:layout_marginTop="12dp"
                        android:background="@drawable/air7_oled_pill"
                        android:gravity="center"
                        android:text="Open Bluetooth Settings"
                        android:textColor="#FFFFFF"
                        android:textSize="13sp"
                        android:fontFamily="sans-serif-medium"
                        android:clickable="true"
                        android:focusable="true" />

                    <LinearLayout
                        android:id="@+id/spatialCard"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="10dp"
                        android:visibility="gone"
                        android:orientation="vertical">

                        <TextView
                            android:id="@+id/spatialStatus"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="Spatial Audio"
                            android:textColor="#FFFFFF" />

                        <TextView
                            android:id="@+id/spatialModeOn"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="On" />

                        <TextView
                            android:id="@+id/spatialModeOff"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:text="Off" />
                    </LinearLayout>

                    <View
                        android:id="@+id/btnNoiseControl"
                        android:layout_width="0dp"
                        android:layout_height="0dp"
                        android:visibility="gone" />

                    <View
                        android:id="@+id/btnAdvancedNoise"
                        android:layout_width="0dp"
                        android:layout_height="0dp"
                        android:visibility="gone" />
                </LinearLayout>
            </LinearLayout>
        </com.spizganed.quickbuds.ui.FadingScrollView>
    </LinearLayout>

    <!-- Preserved legacy overlay anchors required by MainActivity -->
    <FrameLayout
        android:id="@+id/controlsPanel"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:background="#000000"
        android:visibility="gone">
        <View
            android:id="@+id/btnControlsBack"
            android:layout_width="0dp"
            android:layout_height="0dp" />
    </FrameLayout>

    <View
        android:id="@+id/noiseScrim"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:background="#99000000"
        android:visibility="gone" />

    <LinearLayout
        android:id="@+id/noiseSheet"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom"
        android:visibility="gone"
        android:orientation="vertical">
        <View
            android:id="@+id/btnNoiseClose"
            android:layout_width="0dp"
            android:layout_height="0dp" />
    </LinearLayout>
</FrameLayout>
""",
    )

    # Wire live battery bar percentages & direct GestureActivity navigation in MainActivity.kt
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"

    _replace_once(
        root,
        rel,
        """        findViewById<View>(R.id.btnControls).setOnClickListener {
            controlsPanel.visibility = View.VISIBLE
        }""",
        """        findViewById<View>(R.id.btnControls).setOnClickListener {
            startActivity(Intent(this, GestureActivity::class.java))
        }""",
    )

    _replace_once(
        root,
        rel,
        """        statusView.setState(
            state.leftBattery, state.caseBattery, state.rightBattery,
            state.leftStatus, state.rightStatus,
            state.chargingLeft, state.chargingCase, state.chargingRight
        )""",
        """        statusView.setState(
            state.leftBattery, state.caseBattery, state.rightBattery,
            state.leftStatus, state.rightStatus,
            state.chargingLeft, state.chargingCase, state.chargingRight
        )
        findViewById<TextView>(R.id.air7PctLeft)?.text =
            if (state.leftBattery >= 0) state.leftBattery.toString() + "%" else "—"
        findViewById<TextView>(R.id.air7PctCase)?.text =
            if (state.caseBattery >= 0) state.caseBattery.toString() + "%" else "—"
        findViewById<TextView>(R.id.air7PctRight)?.text =
            if (state.rightBattery >= 0) state.rightBattery.toString() + "%" else "—"
        fun air7BarColor(pct: Int): Int = when {
            pct < 0 -> android.graphics.Color.rgb(58, 58, 64)
            pct <= 20 -> android.graphics.Color.rgb(217, 48, 37)
            pct <= 45 -> android.graphics.Color.rgb(234, 179, 8)
            else -> android.graphics.Color.rgb(22, 199, 94)
        }
        findViewById<View>(R.id.air7BarLeft)?.setBackgroundColor(air7BarColor(state.leftBattery))
        findViewById<View>(R.id.air7BarCase)?.setBackgroundColor(air7BarColor(state.caseBattery))
        findViewById<View>(R.id.air7BarRight)?.setBackgroundColor(air7BarColor(state.rightBattery))
        findViewById<TextView>(R.id.deviceStatus)?.text =
            if (state.connected) "Connected · Active" else "Not connected" """,
    )

    _replace_once(
        root,
        rel,
        """        val connectCardFill = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.rgb(25, 25, 25)
        findViewById<View>(R.id.bluetoothCard).background = connectSurface(connectCardFill, 25f)
        batteryCard.background = connectSurface(connectCardFill, 25f)
        styleConnectDeviceHeader()
        ancRow.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)""",
        """        val connectCardFill = android.graphics.Color.rgb(22, 22, 24)
        val oledText = android.graphics.Color.rgb(255, 255, 255)
        val oledSub = android.graphics.Color.rgb(154, 154, 160)
        findViewById<View>(R.id.bluetoothCard).background = connectSurface(connectCardFill, 24f)
        batteryCard.background = connectSurface(connectCardFill, 24f)
        findViewById<View>(R.id.connectContent).background = connectSurface(connectCardFill, 24f)
        styleConnectDeviceHeader()
        ancRow.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)""",
    )

    _replace_once(
        root,
        rel,
        """        findViewById<View>(R.id.connectDivider).setBackgroundColor(p.outline)
        findViewById<TextView>(R.id.connectTitle).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothLabel).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothStateText).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.deviceStatus).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.ancTitle).setTextColor(p.text)
        findViewById<TextView>(R.id.bluetoothSettingsButton).setTextColor(p.text)
        findViewById<TextView>(R.id.deviceExpand).setTextColor(p.textSecondary)
        findViewById<TextView>(R.id.btnMore).setTextColor(p.textSecondary)
        findViewById<ImageView>(R.id.deviceIcon).setColorFilter(p.text)""",
        """        findViewById<View>(R.id.connectDivider).setBackgroundColor(android.graphics.Color.rgb(38, 38, 42))
        findViewById<TextView>(R.id.connectTitle).setTextColor(oledText)
        findViewById<TextView>(R.id.deviceNameText).setTextColor(oledText)
        findViewById<TextView>(R.id.bluetoothLabel).setTextColor(oledText)
        findViewById<TextView>(R.id.bluetoothStateText).setTextColor(oledSub)
        findViewById<TextView>(R.id.deviceStatus).setTextColor(oledSub)
        findViewById<TextView>(R.id.ancTitle).setTextColor(oledText)
        findViewById<TextView>(R.id.bluetoothSettingsButton).setTextColor(oledText)
        findViewById<TextView>(R.id.deviceExpand).setTextColor(oledSub)
        findViewById<TextView>(R.id.btnMore).setTextColor(oledSub)
        findViewById<ImageView>(R.id.deviceIcon).setColorFilter(oledText)""",
    )

    _replace_once(
        root,
        rel,
        """            val thumbChecked = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
            val thumbOff = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.LTGRAY
            val trackChecked = if (p.isLight) android.graphics.Color.BLACK else android.graphics.Color.WHITE
            val trackOff = if (p.isLight) android.graphics.Color.LTGRAY else android.graphics.Color.DKGRAY""",
        """            val thumbChecked = android.graphics.Color.WHITE
            val thumbOff = android.graphics.Color.rgb(228, 228, 232)
            val trackChecked = android.graphics.Color.rgb(45, 130, 255)
            val trackOff = android.graphics.Color.rgb(44, 44, 48)""",
    )

    _replace_once(
        root,
        rel,
        """        val selectedFill = if (p.isLight) android.graphics.Color.rgb(91, 91, 91)
            else android.graphics.Color.rgb(238, 238, 238)
        val idleFill = if (p.isLight) android.graphics.Color.rgb(231, 231, 231)
            else android.graphics.Color.rgb(55, 55, 55)
        val selectedIcon = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
        val idleIcon = if (p.isLight) android.graphics.Color.rgb(75, 75, 75)
            else android.graphics.Color.rgb(205, 205, 205)""",
        """        val selectedFill = android.graphics.Color.WHITE
        val idleFill = android.graphics.Color.rgb(28, 28, 31)
        val selectedIcon = android.graphics.Color.rgb(10, 10, 12)
        val idleIcon = android.graphics.Color.rgb(160, 160, 166)""",
    )

    _replace_once(
        root,
        rel,
        """            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
        """            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
    )

    _replace_once(
        root,
        rel,
        """        val activeBar = if (p.isLight) android.graphics.Color.rgb(93, 93, 93)
            else android.graphics.Color.rgb(235, 235, 235)
        val idleBar = if (p.isLight) android.graphics.Color.rgb(224, 224, 224)
            else android.graphics.Color.rgb(63, 63, 63)""",
        """        val activeBar = android.graphics.Color.rgb(42, 42, 47)
        val idleBar = android.graphics.Color.rgb(15, 15, 18)""",
    )

    _replace_once(
        root,
        rel,
        """                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
        """                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
    )


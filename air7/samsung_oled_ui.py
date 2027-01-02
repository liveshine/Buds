"""Apply the exact 1:1 Samsung One UI + Sony OLED Android UI for realme Buds Air7.

Matches the companion app design pixel-for-pixel in structure, typography, cards,
pill switches, rotary Equalizer dial, Touch Sensor cards, open/closed charging case
status screen, and 3-tab bottom navigation bar (`Sound` | `System` | `Status`):
- Disables QuickBuds' inherited Nothing OS dot-matrix font, dotted borders, dotted
  icon frames, and dot-matrix switches globally via ThemeRes.kt.
- Bundles multi-density Lanczos-smoothed transparent realme Buds Air7 renders into
  res/drawable-{xhdpi,xxhdpi,xxxhdpi,nodpi}/ to eliminate jagged/gritty edges.
- Wires every control straight to QuickBuds' real Air7 (064812) hardware engine.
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
        raise RuntimeError(f"{rel}: expected 1 match for patch block, found {count}:\n{old[:180]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


def _copy_assets(root: Path, assets_dir: Path) -> None:
    names = (
        "buds_air7_pair.png",
        "buds_air7_left.png",
        "buds_air7_right.png",
        "buds_air7_case_open.png",
        "buds_air7_case_closed.png",
    )
    for bucket in ("nodpi", "xhdpi", "xxhdpi", "xxxhdpi"):
        src_dir = assets_dir if bucket == "nodpi" else assets_dir / bucket
        dst_dir = root / f"app/src/main/res/drawable-{bucket}"
        dst_dir.mkdir(parents=True, exist_ok=True)
        for name in names:
            src = src_dir / name
            if not src.exists():
                raise FileNotFoundError(f"Missing smoothed Air7 asset: {src}")
            shutil.copy2(src, dst_dir / name)


def _write_drawables(root: Path) -> None:
    d = "app/src/main/res/drawable"

    # Cards & surfaces — pure #000000 OLED canvas with solid #161618 rounded cards
    _write(root, f"{d}/air7_oled_card.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#161618" />
    <corners android:radius="24dp" />
    <stroke android:width="1dp" android:color="#232327" />
</shape>
""")
    _write(root, f"{d}/air7_oled_card_sm.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#161618" />
    <corners android:radius="22dp" />
    <stroke android:width="1dp" android:color="#232327" />
</shape>
""")
    _write(root, f"{d}/air7_oled_card_red.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#161618" />
    <corners android:radius="22dp" />
    <stroke android:width="1.5dp" android:color="#D93025" />
</shape>
""")
    _write(root, f"{d}/air7_oled_subpanel.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#0D0D0F" />
    <corners android:radius="14dp" />
    <stroke android:width="1dp" android:color="#202024" />
</shape>
""")
    _write(root, f"{d}/air7_oled_pill.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#1D1D21" />
    <corners android:radius="999dp" />
    <stroke android:width="1dp" android:color="#2D2D33" />
</shape>
""")
    _write(root, f"{d}/air7_pill_white.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FFFFFF" />
    <corners android:radius="999dp" />
</shape>
""")
    _write(root, f"{d}/air7_pill_outline.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#0D0D0F" />
    <corners android:radius="999dp" />
    <stroke android:width="1dp" android:color="#2B2B30" />
</shape>
""")
    _write(root, f"{d}/air7_nav_pill_active.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#242428" />
    <corners android:radius="999dp" />
</shape>
""")
    _write(root, f"{d}/air7_anc_pill_active.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#2A2A2F" />
    <corners android:radius="10dp" />
</shape>
""")
    _write(root, f"{d}/air7_badge_left.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#48484C" />
</shape>
""")
    _write(root, f"{d}/air7_badge_right.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#D93025" />
</shape>
""")
    _write(root, f"{d}/air7_badge_case.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#26262A" />
    <corners android:radius="999dp" />
</shape>
""")
    _write(root, f"{d}/air7_dot_online.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#16C75E" />
</shape>
""")
    _write(root, f"{d}/air7_dot_offline.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#636366" />
</shape>
""")
    _write(root, f"{d}/air7_battery_track.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#2D2D31" />
    <corners android:radius="999dp" />
</shape>
""")
    _write(root, f"{d}/air7_battery_fill_green.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#16C75E" />
    <corners android:radius="999dp" />
</shape>
""")
    _write(root, f"{d}/air7_ripple_circle.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#28FFFFFF">
    <item android:id="@android:id/mask">
        <shape android:shape="oval"><solid android:color="#FFFFFF" /></shape>
    </item>
</ripple>
""")

    # Clean solid pill toggle switch drawables (matches Samsung/Sony reference & website 100%)
    _write(root, f"{d}/air7_switch_thumb.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:left="4dp" android:right="4dp" android:top="4dp" android:bottom="4dp">
        <shape android:shape="oval">
            <solid android:color="#FFFFFF" />
            <size android:width="22dp" android:height="22dp" />
        </shape>
    </item>
</layer-list>
""")
    for suffix, color in (("blue", "#2D82FF"), ("green", "#07B552"), ("red", "#D93025")):
        _write(root, f"{d}/air7_switch_track_{suffix}.xml", f"""<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:state_checked="true">
        <layer-list>
            <item>
                <shape android:shape="rectangle">
                    <solid android:color="{color}" />
                    <corners android:radius="999dp" />
                    <size android:width="52dp" android:height="30dp" />
                </shape>
            </item>
            <item android:left="11dp" android:top="10dp" android:bottom="10dp" android:right="39dp">
                <shape android:shape="rectangle">
                    <solid android:color="#E6FFFFFF" />
                    <corners android:radius="1dp" />
                </shape>
            </item>
        </layer-list>
    </item>
    <item>
        <shape android:shape="rectangle">
            <solid android:color="#2C2C30" />
            <corners android:radius="999dp" />
            <size android:width="52dp" android:height="30dp" />
        </shape>
    </item>
</selector>
""")

    # Crisp vector icons (1:1 match to Samsung One UI Noise Controls + Sony OLED headers)
    icons = {
        "ic_air7_more_vert": '<path android:fillColor="#FFFFFFFF" android:pathData="M12,8a2,2 0 1,0 0,-4a2,2 0 0,0 0,4zM12,14a2,2 0 1,0 0,-4a2,2 0 0,0 0,4zM12,20a2,2 0 1,0 0,-4a2,2 0 0,0 0,4z"/>',
        "ic_air7_power": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.9" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M12,3v8M6.6,6.6a8,8 0 1,0 10.8,0"/>',
        "ic_air7_waveform": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.9" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M4,10.5v3M8,7v10M12,4v16M16,7v10M20,10.5v3"/>',
        "ic_air7_node_anc": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.9" android:fillColor="#00000000" android:pathData="M12,3.2a8.8,8.8 0 1,0 0,17.6a8.8,8.8 0 0,0 0,-17.6z"/><path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.9" android:fillColor="#00000000" android:pathData="M12,8.5a3.5,3.5 0 1,0 0,7a3.5,3.5 0 0,0 0,-7z"/>',
        "ic_air7_node_off": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.9" android:fillColor="#00000000" android:pathData="M12,4a8,8 0 1,0 0,16a8,8 0 0,0 0,-16z"/><path android:fillColor="#FFFFFFFF" android:pathData="M12,9.8a2.2,2.2 0 1,0 0,4.4a2.2,2.2 0 0,0 0,-4.4z"/>',
        "ic_air7_node_ambient": '<path android:fillColor="#FFFFFFFF" android:pathData="M12,2.5a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM17.2,4.1a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM20.3,8.5a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM20.3,13.6a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM17.2,17.8a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM12,19.2a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM6.8,17.8a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM3.7,13.6a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM3.7,8.5a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM6.8,4.1a1.15,1.15 0 1,0 0,2.3a1.15,1.15 0 0,0 0,-2.3zM12,7.2a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0zM15.4,9.2a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0zM15.4,12.8a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0zM12,14.8a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0zM8.6,12.8a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0zM8.6,9.2a1.0,1.0 0 1,0 0,2.0a1.0,1.0 0 0,0 0,-2.0z"/>',
        "ic_air7_wind": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M3,8h11a2.5,2.5 0 1,0 -2.5,-2.5M3,12h15a2.5,2.5 0 1,1 -2.5,2.5M3,16h8a2,2 0 1,1 -2,2"/>',
        "ic_air7_sparkles": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M12,3l1.8,5.2L19,10l-5.2,1.8L12,17l-1.8,-5.2L5,10l5.2,-1.8zM19,17l0.8,2.2L22,20l-2.2,0.8L19,23l-0.8,-2.2L16,20l2.2,-0.8z"/>',
        "ic_air7_volume": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M11,5L6,9H3v6h3l5,4V5zM15.5,8.5a5,5 0 0,1 0,7M18.5,5.5a9,9 0 0,1 0,13"/>',
        "ic_air7_sliders": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M4,6h16M4,12h16M4,18h16M8,4v4M16,10v4M11,16v4"/>',
        "ic_air7_info": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.6" android:fillColor="#00000000" android:pathData="M12,3a9,9 0 1,0 0,18a9,9 0 0,0 0,-18z"/><path android:strokeColor="#FF8E8E93" android:strokeWidth="1.8" android:strokeLineCap="round" android:pathData="M12,11v5M12,7.5v0.1"/>',
        "ic_air7_phone": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M21,16.9v3a2,2 0 0,1 -2.2,2A19.8,19.8 0 0,1 3.1,5.2A2,2 0 0,1 5.1,3h3a2,2 0 0,1 2,1.7c0.1,1 0.4,1.9 0.7,2.8a2,2 0 0,1 -0.5,2.1L9,10.9a16,16 0 0,0 4.1,4.1l1.3,-1.3a2,2 0 0,1 2.1,-0.5c0.9,0.3 1.8,0.6 2.8,0.7a2,2 0 0,1 1.7,2z"/>',
        "ic_air7_bt": '<path android:strokeColor="#FF4D97FF" android:strokeWidth="1.9" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M6.5,7.5l11,9L12,21V3l5.5,4.5l-11,9"/>',
        "ic_air7_bell": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M18,8a6,6 0 0,0 -12,0c0,7 -3,9 -3,9h18s-3,-2 -3,-9M13.7,21a2,2 0 0,1 -3.4,0"/>',
        "ic_air7_chevron": '<path android:strokeColor="#FF6E6E73" android:strokeWidth="1.9" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M9,6l6,6l-6,6"/>',
        "ic_air7_nav_sound": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M11,5L6,9H3v6h3l5,4V5zM15.5,8.5a5,5 0 0,1 0,7"/>',
        "ic_air7_nav_system": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M4,6h16M4,12h16M4,18h16M9,4v4M15,10v4M10,16v4"/>',
        "ic_air7_nav_status": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M6.5,7.5l11,9L12,21V3l5.5,4.5l-11,9"/>',
        "ic_air7_gamepad": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M6,11h4M8,9v4M15,11h0.01M18,11h0.01M5,6h14a3,3 0 0,1 3,3v5a4,4 0 0,1 -6.8,2.8L13,15h-2l-2.2,1.8A4,4 0 0,1 2,14V9a3,3 0 0,1 3,-3z"/>',
        "ic_air7_hand": '<path android:strokeColor="#FF8E8E93" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M18,11V6a2,2 0 0,0 -4,0v4M14,10V4a2,2 0 0,0 -4,0v6M10,10V6a2,2 0 0,0 -4,0v8a6,6 0 0,0 12,0v-3a2,2 0 0,0 -4,0"/>',
    }
    for name, paths in icons.items():
        _write(root, f"{d}/{name}.xml", f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    {paths}
</vector>
""")


def _write_eq_dial_view(root: Path) -> None:
    """Custom smooth OLED circular rotary Equalizer dial matching the website SVG."""
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/EqDialView.kt",
        """package com.spizganed.quickbuds.ui

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.util.AttributeSet
import android.view.View
import android.view.animation.DecelerateInterpolator
import kotlin.math.cos
import kotlin.math.sin

class EqDialView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    private var currentAngleDeg = -90f
    private var animator: ValueAnimator? = null

    private val outerFill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#0D0D0F")
        style = Paint.Style.FILL
    }
    private val outerStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(24, 255, 255, 255)
        style = Paint.Style.STROKE
    }
    private val innerFill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#1B1C20")
        style = Paint.Style.FILL
    }
    private val innerStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(150, 45, 130, 255)
        style = Paint.Style.STROKE
    }
    private val dotFill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#0D0D0F")
        style = Paint.Style.FILL
    }
    private val dotStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#2D82FF")
        style = Paint.Style.STROKE
    }
    private val labelPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(235, 255, 255, 255)
        textAlign = Paint.Align.CENTER
    }

    fun setAngleDeg(target: Float, animate: Boolean = true) {
        animator?.cancel()
        if (!animate || width == 0) {
            currentAngleDeg = target
            invalidate()
            return
        }
        animator = ValueAnimator.ofFloat(currentAngleDeg, target).apply {
            duration = 220L
            interpolator = DecelerateInterpolator()
            addUpdateListener {
                currentAngleDeg = it.animatedValue as Float
                invalidate()
            }
            start()
        }
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val density = resources.displayMetrics.density
        val cx = width / 2f
        val cy = height / 2f
        val size = minOf(width, height).toFloat()
        val outerR = size * 0.37f
        val innerR = size * 0.225f

        outerStroke.strokeWidth = 1.5f * density
        innerStroke.strokeWidth = 1.5f * density
        dotStroke.strokeWidth = 2.5f * density
        labelPaint.textSize = 15f * density
        labelPaint.letterSpacing = 0.2f

        canvas.drawCircle(cx, cy, outerR, outerFill)
        canvas.drawCircle(cx, cy, outerR, outerStroke)
        canvas.drawCircle(cx, cy, innerR, innerFill)
        canvas.drawCircle(cx, cy, innerR, innerStroke)

        val rad = Math.toRadians(currentAngleDeg.toDouble())
        val dx = cx + (outerR * cos(rad)).toFloat()
        val dy = cy + (outerR * sin(rad)).toFloat()
        canvas.drawCircle(dx, dy, 5.5f * density, dotFill)
        canvas.drawCircle(dx, dy, 5.5f * density, dotStroke)

        val fm = labelPaint.fontMetrics
        val baseline = cy - (fm.ascent + fm.descent) / 2f
        canvas.drawText("•••", cx, baseline, labelPaint)
    }
}
""",
    )


def _write_activity_main_xml(root: Path) -> None:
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

        <!-- Compact OLED App Bar matching web companion -->
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:orientation="horizontal"
            android:gravity="center_vertical"
            android:paddingStart="18dp"
            android:paddingEnd="10dp"
            android:background="#000000">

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

            <!-- Compatibility hidden buttons -->
            <ImageButton
                android:id="@+id/btnModel"
                android:layout_width="0dp"
                android:layout_height="0dp"
                android:visibility="gone"
                android:contentDescription="@null" />
            <ImageButton
                android:id="@+id/btnDevTools"
                android:layout_width="0dp"
                android:layout_height="0dp"
                android:visibility="gone"
                android:contentDescription="@null" />

            <!-- Clean Power connect/disconnect button -->
            <ImageButton
                android:id="@+id/air7PowerBtn"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:background="@drawable/air7_ripple_circle"
                android:src="@drawable/ic_air7_power"
                android:scaleType="centerInside"
                android:padding="10dp"
                android:contentDescription="Connect or disconnect earbuds" />

            <!-- Clean Overflow menu button (opens SettingsActivity — NO dotted border!) -->
            <ImageButton
                android:id="@+id/btnSettings"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:background="@drawable/air7_ripple_circle"
                android:src="@drawable/ic_air7_more_vert"
                android:scaleType="centerInside"
                android:padding="9dp"
                android:contentDescription="Device options and settings" />

            <!-- Hidden legacy pill kept for MainActivity listener bindings -->
            <LinearLayout
                android:id="@+id/connPill"
                android:layout_width="0dp"
                android:layout_height="0dp"
                android:visibility="gone"
                android:orientation="horizontal">
                <ImageView android:id="@+id/connDot" android:layout_width="0dp" android:layout_height="0dp" android:contentDescription="@null" />
                <TextView android:id="@+id/connText" android:layout_width="0dp" android:layout_height="0dp" />
            </LinearLayout>
        </LinearLayout>

        <!-- Scrollable 3-tab body -->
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
                android:paddingBottom="88dp">

                <!-- Update Available Card -->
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
                        android:textColor="#8E8E93"
                        android:textSize="12sp"
                        android:fontFamily="sans-serif" />
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="12dp"
                        android:orientation="horizontal">
                        <TextView
                            android:id="@+id/updateNow"
                            android:layout_width="wrap_content"
                            android:layout_height="36dp"
                            android:background="@drawable/air7_pill_white"
                            android:gravity="center"
                            android:paddingStart="18dp"
                            android:paddingEnd="18dp"
                            android:text="Update now"
                            android:textColor="#0A0A0A"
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
                            android:textSize="12sp"
                            android:fontFamily="sans-serif" />
                    </LinearLayout>
                </LinearLayout>

                <!-- ===================== TAB 1: SOUND ===================== -->
                <LinearLayout
                    android:id="@+id/tabSound"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical">

                    <!-- Hero Card with crisp floating realme Buds Air7 pair -->
                    <FrameLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="2dp">

                        <LinearLayout
                            android:id="@+id/batteryCard"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="76dp"
                            android:background="@drawable/air7_oled_card"
                            android:orientation="vertical"
                            android:gravity="center_horizontal"
                            android:paddingStart="20dp"
                            android:paddingEnd="20dp"
                            android:paddingTop="68dp"
                            android:paddingBottom="20dp">

                            <TextView
                                android:id="@+id/deviceNameText"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:text="realme Buds Air7"
                                android:textColor="#FFFFFF"
                                android:textSize="19sp"
                                android:fontFamily="sans-serif-medium" />

                            <LinearLayout
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginTop="5dp"
                                android:gravity="center_vertical"
                                android:orientation="horizontal">
                                <View
                                    android:id="@+id/air7StatusDot"
                                    android:layout_width="6dp"
                                    android:layout_height="6dp"
                                    android:layout_marginEnd="6dp"
                                    android:background="@drawable/air7_dot_offline" />
                                <TextView
                                    android:id="@+id/deviceStatus"
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:text="Disconnected"
                                    android:textColor="#A1A1A6"
                                    android:textSize="12.5sp"
                                    android:fontFamily="sans-serif" />
                            </LinearLayout>

                            <!-- Hidden compatibility views -->
                            <ImageView android:id="@+id/deviceIcon" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" android:contentDescription="@null" />
                            <TextView android:id="@+id/deviceExpand" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" />
                            <View android:id="@+id/connectDivider" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" />

                            <!-- Thin horizontal L / CASE / R battery bars (exact website match) -->
                            <LinearLayout
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:layout_marginTop="18dp"
                                android:orientation="horizontal">

                                <LinearLayout
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:gravity="center_horizontal"
                                    android:orientation="vertical"
                                    android:paddingEnd="8dp">
                                    <FrameLayout
                                        android:layout_width="match_parent"
                                        android:layout_height="4dp"
                                        android:layout_marginStart="6dp"
                                        android:layout_marginEnd="6dp"
                                        android:background="@drawable/air7_battery_track">
                                        <View
                                            android:id="@+id/air7BarLeft"
                                            android:layout_width="match_parent"
                                            android:layout_height="match_parent"
                                            android:scaleX="0"
                                            android:background="@drawable/air7_battery_fill_green" />
                                    </FrameLayout>
                                    <LinearLayout
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:gravity="center_vertical"
                                        android:orientation="horizontal">
                                        <TextView
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:text="L"
                                            android:textColor="#8E8E93"
                                            android:textSize="11sp"
                                            android:fontFamily="sans-serif-medium" />
                                        <TextView
                                            android:id="@+id/air7PctLeft"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginStart="5dp"
                                            android:text="--"
                                            android:textColor="#F5F5F7"
                                            android:textSize="12sp"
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
                                    <FrameLayout
                                        android:layout_width="match_parent"
                                        android:layout_height="4dp"
                                        android:layout_marginStart="6dp"
                                        android:layout_marginEnd="6dp"
                                        android:background="@drawable/air7_battery_track">
                                        <View
                                            android:id="@+id/air7BarCase"
                                            android:layout_width="match_parent"
                                            android:layout_height="match_parent"
                                            android:scaleX="0"
                                            android:background="@drawable/air7_battery_fill_green" />
                                    </FrameLayout>
                                    <LinearLayout
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:gravity="center_vertical"
                                        android:orientation="horizontal">
                                        <TextView
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:text="CASE"
                                            android:textColor="#8E8E93"
                                            android:textSize="10.5sp"
                                            android:fontFamily="sans-serif-medium" />
                                        <TextView
                                            android:id="@+id/air7PctCase"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginStart="5dp"
                                            android:text="--"
                                            android:textColor="#F5F5F7"
                                            android:textSize="12sp"
                                            android:fontFamily="sans-serif-medium" />
                                    </LinearLayout>
                                </LinearLayout>

                                <LinearLayout
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:gravity="center_horizontal"
                                    android:orientation="vertical"
                                    android:paddingStart="8dp">
                                    <FrameLayout
                                        android:layout_width="match_parent"
                                        android:layout_height="4dp"
                                        android:layout_marginStart="6dp"
                                        android:layout_marginEnd="6dp"
                                        android:background="@drawable/air7_battery_track">
                                        <View
                                            android:id="@+id/air7BarRight"
                                            android:layout_width="match_parent"
                                            android:layout_height="match_parent"
                                            android:scaleX="0"
                                            android:background="@drawable/air7_battery_fill_green" />
                                    </FrameLayout>
                                    <LinearLayout
                                        android:layout_width="wrap_content"
                                        android:layout_height="wrap_content"
                                        android:layout_marginTop="8dp"
                                        android:gravity="center_vertical"
                                        android:orientation="horizontal">
                                        <TextView
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:text="R"
                                            android:textColor="#8E8E93"
                                            android:textSize="11sp"
                                            android:fontFamily="sans-serif-medium" />
                                        <TextView
                                            android:id="@+id/air7PctRight"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginStart="5dp"
                                            android:text="--"
                                            android:textColor="#F5F5F7"
                                            android:textSize="12sp"
                                            android:fontFamily="sans-serif-medium" />
                                    </LinearLayout>
                                </LinearLayout>
                            </LinearLayout>

                            <FrameLayout
                                android:id="@+id/statusSlot"
                                android:layout_width="0dp"
                                android:layout_height="0dp"
                                android:visibility="gone" />
                        </LinearLayout>

                        <!-- Silky-smooth multi-density realme Buds Air7 pair render -->
                        <ImageView
                            android:layout_width="216dp"
                            android:layout_height="132dp"
                            android:layout_gravity="top|center_horizontal"
                            android:adjustViewBounds="true"
                            android:scaleType="fitCenter"
                            android:src="@drawable/buds_air7_pair"
                            android:contentDescription="realme Buds Air7" />
                    </FrameLayout>

                    <!-- Noise Controls Card (Samsung One UI 3-node rail + segmented ANC bar + Wind toggle) -->
                    <LinearLayout
                        android:id="@+id/connectContent"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical">

                        <LinearLayout
                            android:id="@+id/ancRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:orientation="vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="20dp"
                            android:paddingTop="18dp"
                            android:paddingBottom="16dp">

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
                                    android:textSize="16sp"
                                    android:fontFamily="sans-serif-medium" />
                                <ImageView
                                    android:layout_width="18dp"
                                    android:layout_height="18dp"
                                    android:src="@drawable/ic_air7_waveform"
                                    android:contentDescription="@null" />
                            </LinearLayout>

                            <FrameLayout
                                android:id="@+id/ancSlot"
                                android:layout_width="0dp"
                                android:layout_height="0dp"
                                android:visibility="gone" />

                            <!-- 3-Node Connected Rail -->
                            <FrameLayout
                                android:id="@+id/modeOptionsRow"
                                android:layout_width="match_parent"
                                android:layout_height="wrap_content"
                                android:layout_marginTop="20dp">

                                <View
                                    android:layout_width="match_parent"
                                    android:layout_height="1.5dp"
                                    android:layout_marginStart="50dp"
                                    android:layout_marginEnd="50dp"
                                    android:layout_marginTop="23dp"
                                    android:background="#2E2E33" />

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
                                            android:layout_width="46dp"
                                            android:layout_height="46dp"
                                            android:src="@drawable/ic_air7_node_anc"
                                            android:scaleType="centerInside"
                                            android:padding="13dp"
                                            android:contentDescription="Active Noise Canceling" />
                                        <TextView
                                            android:id="@+id/modeLabelAnc"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginTop="8dp"
                                            android:gravity="center"
                                            android:text="Active Noise\nCanceling"
                                            android:textColor="#FFFFFF"
                                            android:textSize="11.5sp"
                                            android:fontFamily="sans-serif-medium" />
                                    </LinearLayout>

                                    <LinearLayout
                                        android:layout_width="0dp"
                                        android:layout_height="wrap_content"
                                        android:layout_weight="1"
                                        android:gravity="center_horizontal"
                                        android:orientation="vertical">
                                        <ImageButton
                                            android:id="@+id/modeOff"
                                            android:layout_width="46dp"
                                            android:layout_height="46dp"
                                            android:src="@drawable/ic_air7_node_off"
                                            android:scaleType="centerInside"
                                            android:padding="13dp"
                                            android:contentDescription="Off" />
                                        <TextView
                                            android:id="@+id/modeLabelOff"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginTop="8dp"
                                            android:text="Off"
                                            android:textColor="#8E8E93"
                                            android:textSize="11.5sp"
                                            android:fontFamily="sans-serif" />
                                    </LinearLayout>

                                    <LinearLayout
                                        android:layout_width="0dp"
                                        android:layout_height="wrap_content"
                                        android:layout_weight="1"
                                        android:gravity="center_horizontal"
                                        android:orientation="vertical">
                                        <ImageButton
                                            android:id="@+id/modeTransparency"
                                            android:layout_width="46dp"
                                            android:layout_height="46dp"
                                            android:src="@drawable/ic_air7_node_ambient"
                                            android:scaleType="centerInside"
                                            android:padding="13dp"
                                            android:contentDescription="Ambient Sound" />
                                        <TextView
                                            android:id="@+id/modeLabelTransparency"
                                            android:layout_width="wrap_content"
                                            android:layout_height="wrap_content"
                                            android:layout_marginTop="8dp"
                                            android:gravity="center"
                                            android:text="Ambient\nSound"
                                            android:textColor="#8E8E93"
                                            android:textSize="11.5sp"
                                            android:fontFamily="sans-serif" />
                                    </LinearLayout>
                                </LinearLayout>
                            </FrameLayout>

                            <!-- Segmented 4-level ANC Strength Bar (text inside pills — matches website!) -->
                            <LinearLayout
                                android:id="@+id/ancLevelsRow"
                                android:layout_width="match_parent"
                                android:layout_height="44dp"
                                android:layout_marginTop="16dp"
                                android:background="@drawable/air7_oled_subpanel"
                                android:padding="4dp"
                                android:orientation="horizontal">

                                <FrameLayout
                                    android:id="@+id/levelLow"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:clickable="true"
                                    android:focusable="true">
                                    <View android:id="@+id/levelBarLow" android:layout_width="match_parent" android:layout_height="match_parent" />
                                    <TextView
                                        android:id="@+id/levelLabelLow"
                                        android:layout_width="match_parent"
                                        android:layout_height="match_parent"
                                        android:gravity="center"
                                        android:text="Mild"
                                        android:textColor="#8E8E93"
                                        android:textSize="11.5sp"
                                        android:fontFamily="sans-serif-medium" />
                                </FrameLayout>

                                <FrameLayout
                                    android:id="@+id/levelMid"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:clickable="true"
                                    android:focusable="true">
                                    <View android:id="@+id/levelBarMid" android:layout_width="match_parent" android:layout_height="match_parent" />
                                    <TextView
                                        android:id="@+id/levelLabelMid"
                                        android:layout_width="match_parent"
                                        android:layout_height="match_parent"
                                        android:gravity="center"
                                        android:text="Moderate"
                                        android:textColor="#8E8E93"
                                        android:textSize="11.5sp"
                                        android:fontFamily="sans-serif-medium" />
                                </FrameLayout>

                                <FrameLayout
                                    android:id="@+id/levelHigh"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:clickable="true"
                                    android:focusable="true">
                                    <View android:id="@+id/levelBarHigh" android:layout_width="match_parent" android:layout_height="match_parent" />
                                    <TextView
                                        android:id="@+id/levelLabelHigh"
                                        android:layout_width="match_parent"
                                        android:layout_height="match_parent"
                                        android:gravity="center"
                                        android:text="Deep"
                                        android:textColor="#FFFFFF"
                                        android:textSize="11.5sp"
                                        android:fontFamily="sans-serif-medium" />
                                </FrameLayout>

                                <FrameLayout
                                    android:id="@+id/levelAdaptive"
                                    android:layout_width="0dp"
                                    android:layout_height="match_parent"
                                    android:layout_weight="1"
                                    android:clickable="true"
                                    android:focusable="true">
                                    <View android:id="@+id/levelBarAdaptive" android:layout_width="match_parent" android:layout_height="match_parent" />
                                    <TextView
                                        android:id="@+id/levelLabelAdaptive"
                                        android:layout_width="match_parent"
                                        android:layout_height="match_parent"
                                        android:gravity="center"
                                        android:text="AUTO"
                                        android:textColor="#8E8E93"
                                        android:textSize="11.5sp"
                                        android:fontFamily="sans-serif-medium" />
                                </FrameLayout>
                            </LinearLayout>
                        </LinearLayout>

                        <View
                            android:layout_width="match_parent"
                            android:layout_height="1dp"
                            android:background="#232327" />

                        <!-- Wind Noise Reduction row -->
                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:orientation="horizontal"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView
                                android:layout_width="18dp"
                                android:layout_height="18dp"
                                android:src="@drawable/ic_air7_wind"
                                android:contentDescription="@null" />
                            <LinearLayout
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="12dp"
                                android:layout_marginEnd="10dp"
                                android:orientation="vertical">
                                <TextView
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:text="Wind Noise Reduction"
                                    android:textColor="#FFFFFF"
                                    android:textSize="14sp"
                                    android:fontFamily="sans-serif-medium" />
                                <TextView
                                    android:layout_width="wrap_content"
                                    android:layout_height="wrap_content"
                                    android:text="Filters outdoor airflow turbulence"
                                    android:textColor="#8E8E93"
                                    android:textSize="11sp"
                                    android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7WindSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_blue"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Equalizer Rotary Dial Card (EXACT match to website!) -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical"
                        android:paddingStart="20dp"
                        android:paddingEnd="20dp"
                        android:paddingTop="16dp"
                        android:paddingBottom="18dp">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:orientation="horizontal">
                            <TextView
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:text="Equalizer"
                                android:textColor="#FFFFFF"
                                android:textSize="16sp"
                                android:fontFamily="sans-serif-medium" />
                            <ImageButton
                                android:id="@+id/btnEqualizer"
                                android:layout_width="34dp"
                                android:layout_height="34dp"
                                android:background="@drawable/air7_ripple_circle"
                                android:src="@drawable/ic_air7_sliders"
                                android:scaleType="centerInside"
                                android:padding="8dp"
                                android:contentDescription="Open Equalizer Studio" />
                        </LinearLayout>

                        <FrameLayout
                            android:layout_width="match_parent"
                            android:layout_height="172dp"
                            android:layout_marginTop="6dp">

                            <com.spizganed.quickbuds.ui.EqDialView
                                android:id="@+id/air7EqDial"
                                android:layout_width="156dp"
                                android:layout_height="156dp"
                                android:layout_gravity="bottom|center_horizontal"
                                android:clickable="true"
                                android:focusable="true"
                                android:contentDescription="Open 6-band Equalizer Studio" />

                            <TextView
                                android:id="@+id/eqPresetSerenade"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_gravity="top|center_horizontal"
                                android:padding="4dp"
                                android:text="Serenade"
                                android:textColor="#4D97FF"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium"
                                android:clickable="true"
                                android:focusable="true" />

                            <TextView
                                android:id="@+id/eqPresetOriginal"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_gravity="top|start"
                                android:layout_marginStart="20dp"
                                android:layout_marginTop="18dp"
                                android:padding="4dp"
                                android:text="Original"
                                android:textColor="#8E8E93"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium"
                                android:clickable="true"
                                android:focusable="true" />

                            <TextView
                                android:id="@+id/eqPresetClear"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_gravity="top|end"
                                android:layout_marginEnd="22dp"
                                android:layout_marginTop="18dp"
                                android:padding="4dp"
                                android:text="Clear"
                                android:textColor="#8E8E93"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium"
                                android:clickable="true"
                                android:focusable="true" />

                            <TextView
                                android:id="@+id/eqPresetBass"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_gravity="bottom|start"
                                android:layout_marginBottom="28dp"
                                android:padding="4dp"
                                android:text="Pure Bass"
                                android:textColor="#8E8E93"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium"
                                android:clickable="true"
                                android:focusable="true" />

                            <TextView
                                android:id="@+id/eqPresetCustom"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_gravity="bottom|end"
                                android:layout_marginBottom="28dp"
                                android:padding="4dp"
                                android:text="Custom"
                                android:textColor="#8E8E93"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium"
                                android:clickable="true"
                                android:focusable="true" />
                        </FrameLayout>

                        <TextView
                            android:id="@+id/air7EqDesc"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="4dp"
                            android:gravity="center"
                            android:text="Balanced studio tuning with warm midrange presence."
                            android:textColor="#8E8E93"
                            android:textSize="11.5sp"
                            android:fontFamily="sans-serif" />
                    </LinearLayout>

                    <!-- Real Audio Enhancements Card (Spatial Audio, Golden Sound, Volume Enhancer) -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_sparkles" android:contentDescription="@null" />
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Spatial Audio" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="360° wide soundstage processing" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7SpatialSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_blue"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_waveform" android:contentDescription="@null" />
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Golden Sound" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Ear-canal frequency compensation" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7GoldenSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_blue"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_volume" android:contentDescription="@null" />
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Volume Enhancer" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Voice boost and extra output headroom" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7VolumeSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_blue"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Hidden legacy featureList container kept for MainActivity bindings -->
                    <LinearLayout
                        android:id="@+id/featureList"
                        android:layout_width="0dp"
                        android:layout_height="0dp"
                        android:visibility="gone"
                        android:orientation="vertical" />
                </LinearLayout>

                <!-- ===================== TAB 2: SYSTEM ===================== -->
                <LinearLayout
                    android:id="@+id/tabSystem"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="6dp"
                    android:orientation="vertical"
                    android:visibility="gone">

                    <!-- Automatic In-Ear Detection -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:background="@drawable/air7_oled_card_sm"
                        android:gravity="center_vertical"
                        android:paddingStart="20dp"
                        android:paddingEnd="18dp"
                        android:paddingTop="14dp"
                        android:paddingBottom="14dp">
                        <TextView
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:text="Automatic In-Ear Detection"
                            android:textColor="#FFFFFF"
                            android:textSize="14.5sp"
                            android:fontFamily="sans-serif-medium" />
                        <Switch
                            android:id="@+id/air7WearSwitch"
                            android:layout_width="wrap_content"
                            android:layout_height="wrap_content"
                            android:showText="false"
                            android:splitTrack="false"
                            android:switchMinWidth="52dp"
                            android:track="@drawable/air7_switch_track_green"
                            android:thumb="@drawable/air7_switch_thumb" />
                    </LinearLayout>

                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="8dp"
                        android:paddingStart="6dp"
                        android:paddingEnd="6dp"
                        android:text="Automatically pauses playback when removed and resumes when placed in your ear."
                        android:textColor="#8E8E93"
                        android:textSize="11.5sp"
                        android:fontFamily="sans-serif" />

                    <!-- Touch Sensor Function L/R Cards (EXACT website match!) -->
                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="18dp"
                        android:layout_marginStart="2dp"
                        android:text="Touch Sensor Function"
                        android:textColor="#FFFFFF"
                        android:textSize="15.5sp"
                        android:fontFamily="sans-serif-medium" />

                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="12dp"
                        android:orientation="horizontal">

                        <LinearLayout
                            android:id="@+id/air7CardLeft"
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:layout_marginEnd="6dp"
                            android:background="@drawable/air7_oled_card_red"
                            android:orientation="vertical"
                            android:gravity="center_horizontal"
                            android:padding="14dp"
                            android:clickable="true"
                            android:focusable="true">

                            <FrameLayout android:layout_width="match_parent" android:layout_height="wrap_content">
                                <TextView
                                    android:layout_width="24dp"
                                    android:layout_height="24dp"
                                    android:layout_gravity="start|center_vertical"
                                    android:background="@drawable/air7_badge_left"
                                    android:gravity="center"
                                    android:text="L"
                                    android:textColor="#FFFFFF"
                                    android:textSize="11.5sp"
                                    android:fontFamily="sans-serif-medium" />
                                <ImageView
                                    android:layout_width="18dp"
                                    android:layout_height="18dp"
                                    android:layout_gravity="end|center_vertical"
                                    android:src="@drawable/ic_air7_info"
                                    android:contentDescription="@null" />
                            </FrameLayout>

                            <ImageView
                                android:layout_width="104dp"
                                android:layout_height="112dp"
                                android:layout_marginTop="6dp"
                                android:adjustViewBounds="true"
                                android:scaleType="fitCenter"
                                android:src="@drawable/buds_air7_left"
                                android:contentDescription="Left realme Buds Air7" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginTop="8dp"
                                android:text="Left Earbud"
                                android:textColor="#FFFFFF"
                                android:textSize="13sp"
                                android:fontFamily="sans-serif-medium" />
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/air7CardRight"
                            android:layout_width="0dp"
                            android:layout_height="wrap_content"
                            android:layout_weight="1"
                            android:layout_marginStart="6dp"
                            android:background="@drawable/air7_oled_card_sm"
                            android:orientation="vertical"
                            android:gravity="center_horizontal"
                            android:padding="14dp"
                            android:clickable="true"
                            android:focusable="true">

                            <FrameLayout android:layout_width="match_parent" android:layout_height="wrap_content">
                                <TextView
                                    android:layout_width="24dp"
                                    android:layout_height="24dp"
                                    android:layout_gravity="start|center_vertical"
                                    android:background="@drawable/air7_badge_right"
                                    android:gravity="center"
                                    android:text="R"
                                    android:textColor="#FFFFFF"
                                    android:textSize="11.5sp"
                                    android:fontFamily="sans-serif-medium" />
                                <ImageView
                                    android:layout_width="18dp"
                                    android:layout_height="18dp"
                                    android:layout_gravity="end|center_vertical"
                                    android:src="@drawable/ic_air7_info"
                                    android:contentDescription="@null" />
                            </FrameLayout>

                            <ImageView
                                android:layout_width="104dp"
                                android:layout_height="112dp"
                                android:layout_marginTop="6dp"
                                android:adjustViewBounds="true"
                                android:scaleType="fitCenter"
                                android:src="@drawable/buds_air7_right"
                                android:contentDescription="Right realme Buds Air7" />

                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginTop="8dp"
                                android:text="Right Earbud"
                                android:textColor="#FFFFFF"
                                android:textSize="13sp"
                                android:fontFamily="sans-serif-medium" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Tap Gestures launcher card -->
                    <LinearLayout
                        android:id="@+id/btnControls"
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card_sm"
                        android:gravity="center_vertical"
                        android:paddingStart="18dp"
                        android:paddingEnd="16dp"
                        android:paddingTop="15dp"
                        android:paddingBottom="15dp"
                        android:clickable="true"
                        android:focusable="true">
                        <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_hand" android:contentDescription="@null" />
                        <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Tap Gestures &amp; ANC Cycle" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Double tap, triple tap &amp; hold 2–3s" android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
                        </LinearLayout>
                        <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_chevron" android:contentDescription="@null" />
                    </LinearLayout>

                    <!-- Game Mode & Auto-Answer Calls Card -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card_sm"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_gamepad" android:contentDescription="@null" />
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Game Mode (45ms)" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Low-latency Bluetooth audio link" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7GameSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_green"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_phone" android:contentDescription="@null" />
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Auto-Answer Calls" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Answer incoming calls when placed in ear" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7AutoAnswerSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_green"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>
                    </LinearLayout>
                </LinearLayout>

                <!-- ===================== TAB 3: STATUS ===================== -->
                <LinearLayout
                    android:id="@+id/tabStatus"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="6dp"
                    android:orientation="vertical"
                    android:visibility="gone">

                    <!-- Open Translucent-Lid Case Showcase -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical">

                        <ImageView
                            android:layout_width="196dp"
                            android:layout_height="210dp"
                            android:layout_gravity="center_horizontal"
                            android:layout_marginTop="14dp"
                            android:layout_marginBottom="10dp"
                            android:adjustViewBounds="true"
                            android:scaleType="fitCenter"
                            android:src="@drawable/buds_air7_case_open"
                            android:contentDescription="realme Buds Air7 open charging case" />

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:id="@+id/bluetoothCard"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="14dp"
                            android:paddingBottom="14dp"
                            android:clickable="true"
                            android:focusable="true">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:id="@+id/bluetoothLabel" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Bluetooth" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Open Android Bluetooth pairing" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <TextView
                                android:id="@+id/bluetoothStateText"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:layout_marginEnd="10dp"
                                android:text="On"
                                android:textColor="#8E8E93"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif" />
                            <Switch
                                android:id="@+id/bluetoothSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_red"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Connected Device Card with real Hi-Res closed case -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical">

                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="13dp"
                            android:paddingBottom="13dp">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_bt" android:contentDescription="@null" />
                            <TextView
                                android:layout_width="0dp"
                                android:layout_height="wrap_content"
                                android:layout_weight="1"
                                android:layout_marginStart="8dp"
                                android:text="Connected device"
                                android:textColor="#FFFFFF"
                                android:textSize="14sp"
                                android:fontFamily="sans-serif-medium" />
                            <ImageView
                                android:layout_width="90dp"
                                android:layout_height="34dp"
                                android:adjustViewBounds="true"
                                android:scaleType="fitCenter"
                                android:src="@drawable/buds_air7_case_closed"
                                android:contentDescription="realme Buds Air7 Hi-Res case" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:gravity="center_vertical" android:paddingStart="20dp" android:paddingEnd="20dp">
                            <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="Model name" android:textColor="#8E8E93" android:textSize="13sp" android:fontFamily="sans-serif" />
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="realme Buds Air7" android:textColor="#FFFFFF" android:textSize="13sp" android:fontFamily="sans-serif-medium" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:layout_marginStart="20dp" android:layout_marginEnd="20dp" android:background="#202024" />

                        <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:gravity="center_vertical" android:paddingStart="20dp" android:paddingEnd="20dp">
                            <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="Model ID" android:textColor="#8E8E93" android:textSize="13sp" android:fontFamily="sans-serif" />
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="064812 · RMX3892" android:textColor="#E5E5EA" android:textSize="12.5sp" android:fontFamily="monospace" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:layout_marginStart="20dp" android:layout_marginEnd="20dp" android:background="#202024" />

                        <LinearLayout android:layout_width="match_parent" android:layout_height="52dp" android:gravity="center_vertical" android:paddingStart="20dp" android:paddingEnd="18dp">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Hi-Res Audio (LHDC 5.0)" android:textColor="#FFFFFF" android:textSize="13.5sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:id="@+id/air7CodecLabel" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="High-definition Bluetooth audio" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <Switch
                                android:id="@+id/air7HiresSwitch"
                                android:layout_width="wrap_content"
                                android:layout_height="wrap_content"
                                android:showText="false"
                                android:splitTrack="false"
                                android:switchMinWidth="52dp"
                                android:track="@drawable/air7_switch_track_blue"
                                android:thumb="@drawable/air7_switch_thumb" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Find My Earbuds Card -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical"
                        android:padding="18dp">
                        <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical">
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_bell" android:contentDescription="@null" />
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginStart="8dp" android:text="Find My Earbuds" android:textColor="#FFFFFF" android:textSize="14.5sp" android:fontFamily="sans-serif-medium" />
                        </LinearLayout>
                        <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginTop="4dp" android:text="Play a locator chime from your earbuds." android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
                        <TextView
                            android:id="@+id/air7BtnFind"
                            android:layout_width="match_parent"
                            android:layout_height="42dp"
                            android:layout_marginTop="12dp"
                            android:background="@drawable/air7_pill_outline"
                            android:gravity="center"
                            android:text="Find Earbuds"
                            android:textColor="#FFFFFF"
                            android:textSize="12.5sp"
                            android:fontFamily="sans-serif-medium"
                            android:clickable="true"
                            android:focusable="true" />
                    </LinearLayout>

                    <!-- Fit Test & Dual Device -->
                    <LinearLayout
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="14dp"
                        android:background="@drawable/air7_oled_card"
                        android:orientation="vertical">

                        <LinearLayout
                            android:id="@+id/air7BtnFitTest"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="15dp"
                            android:paddingBottom="15dp"
                            android:clickable="true"
                            android:focusable="true">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Earbud Tip Fit Test" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Check passive silicone seal" android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <TextView
                                android:layout_width="wrap_content"
                                android:layout_height="34dp"
                                android:background="@drawable/air7_pill_white"
                                android:gravity="center"
                                android:paddingStart="18dp"
                                android:paddingEnd="18dp"
                                android:text="Start"
                                android:textColor="#0A0A0A"
                                android:textSize="12sp"
                                android:fontFamily="sans-serif-medium" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:id="@+id/air7BtnDual"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="16dp"
                            android:paddingTop="15dp"
                            android:paddingBottom="15dp"
                            android:clickable="true"
                            android:focusable="true">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Dual Device Connection" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Manage two active paired devices" android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_chevron" android:contentDescription="@null" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#232327" />

                        <LinearLayout
                            android:id="@+id/air7BtnSettingsRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="16dp"
                            android:paddingTop="15dp"
                            android:paddingBottom="15dp"
                            android:clickable="true"
                            android:focusable="true">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Settings &amp; App Updates" android:textColor="#FFFFFF" android:textSize="14sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Updates, notifications, privacy &amp; theme" android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_air7_chevron" android:contentDescription="@null" />
                        </LinearLayout>
                    </LinearLayout>

                    <!-- Compatibility hidden views -->
                    <TextView android:id="@+id/btnMore" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" />
                    <LinearLayout android:id="@+id/moreControls" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" android:orientation="vertical">
                        <TextView android:id="@+id/bluetoothSettingsButton" android:layout_width="0dp" android:layout_height="0dp" />
                        <LinearLayout android:id="@+id/spatialCard" android:layout_width="0dp" android:layout_height="0dp" android:orientation="vertical">
                            <TextView android:id="@+id/spatialStatus" android:layout_width="0dp" android:layout_height="0dp" />
                            <TextView android:id="@+id/spatialModeOn" android:layout_width="0dp" android:layout_height="0dp" />
                            <TextView android:id="@+id/spatialModeOff" android:layout_width="0dp" android:layout_height="0dp" />
                        </LinearLayout>
                        <View android:id="@+id/btnNoiseControl" android:layout_width="0dp" android:layout_height="0dp" />
                        <View android:id="@+id/btnAdvancedNoise" android:layout_width="0dp" android:layout_height="0dp" />
                    </LinearLayout>
                </LinearLayout>
            </LinearLayout>
        </com.spizganed.quickbuds.ui.FadingScrollView>

        <!-- Fixed Android Bottom Navigation Bar (Sound | System | Status — EXACT website match!) -->
        <LinearLayout
            android:id="@+id/air7BottomNav"
            android:layout_width="match_parent"
            android:layout_height="64dp"
            android:orientation="horizontal"
            android:background="#0A0A0C"
            android:gravity="center_vertical">

            <LinearLayout
                android:id="@+id/navSound"
                android:layout_width="0dp"
                android:layout_height="match_parent"
                android:layout_weight="1"
                android:gravity="center"
                android:orientation="vertical"
                android:clickable="true"
                android:focusable="true">
                <FrameLayout
                    android:id="@+id/navSoundPill"
                    android:layout_width="52dp"
                    android:layout_height="28dp"
                    android:background="@drawable/air7_nav_pill_active">
                    <ImageView
                        android:id="@+id/navSoundIcon"
                        android:layout_width="18dp"
                        android:layout_height="18dp"
                        android:layout_gravity="center"
                        android:src="@drawable/ic_air7_nav_sound"
                        android:contentDescription="Sound" />
                </FrameLayout>
                <TextView
                    android:id="@+id/navSoundLabel"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="3dp"
                    android:text="Sound"
                    android:textColor="#FFFFFF"
                    android:textSize="11sp"
                    android:fontFamily="sans-serif-medium" />
            </LinearLayout>

            <LinearLayout
                android:id="@+id/navSystem"
                android:layout_width="0dp"
                android:layout_height="match_parent"
                android:layout_weight="1"
                android:gravity="center"
                android:orientation="vertical"
                android:clickable="true"
                android:focusable="true">
                <FrameLayout
                    android:id="@+id/navSystemPill"
                    android:layout_width="52dp"
                    android:layout_height="28dp">
                    <ImageView
                        android:id="@+id/navSystemIcon"
                        android:layout_width="18dp"
                        android:layout_height="18dp"
                        android:layout_gravity="center"
                        android:src="@drawable/ic_air7_nav_system"
                        android:contentDescription="System" />
                </FrameLayout>
                <TextView
                    android:id="@+id/navSystemLabel"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="3dp"
                    android:text="System"
                    android:textColor="#7C7C82"
                    android:textSize="11sp"
                    android:fontFamily="sans-serif-medium" />
            </LinearLayout>

            <LinearLayout
                android:id="@+id/navStatus"
                android:layout_width="0dp"
                android:layout_height="match_parent"
                android:layout_weight="1"
                android:gravity="center"
                android:orientation="vertical"
                android:clickable="true"
                android:focusable="true">
                <FrameLayout
                    android:id="@+id/navStatusPill"
                    android:layout_width="52dp"
                    android:layout_height="28dp">
                    <ImageView
                        android:id="@+id/navStatusIcon"
                        android:layout_width="18dp"
                        android:layout_height="18dp"
                        android:layout_gravity="center"
                        android:src="@drawable/ic_air7_nav_status"
                        android:contentDescription="Status" />
                </FrameLayout>
                <TextView
                    android:id="@+id/navStatusLabel"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="3dp"
                    android:text="Status"
                    android:textColor="#7C7C82"
                    android:textSize="11sp"
                    android:fontFamily="sans-serif-medium" />
            </LinearLayout>
        </LinearLayout>
    </LinearLayout>

    <!-- Preserved legacy overlay anchors required by MainActivity -->
    <FrameLayout
        android:id="@+id/controlsPanel"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:visibility="gone">
        <View android:id="@+id/btnControlsBack" android:layout_width="0dp" android:layout_height="0dp" />
    </FrameLayout>
    <View android:id="@+id/noiseScrim" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" />
    <LinearLayout android:id="@+id/noiseSheet" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone" android:orientation="vertical">
        <View android:id="@+id/btnNoiseClose" android:layout_width="0dp" android:layout_height="0dp" />
    </LinearLayout>
</FrameLayout>
""",
    )


def _patch_theme_res(root: Path) -> None:
    """Unify OLED palette, dialogs, bottom sheets, cards, switches & segments globally."""
    # 1. Disable Material You wallpaper / auto-light overrides and lock OLED palette tokens
    pal_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/Palette.kt"
    _replace_once(
        root,
        pal_rel,
        "    val container get() = if (glass) (if (glassLight) 0x80FFFFFF.toInt() else GLASS_FILL) else blend(blend(card, text, if (!isLight && luminance(card) < 0.005) 0.09f else 0f), accent, if (isLight) 0.05f else 0.08f)",
        "    val container get() = if (glass) (if (glassLight) 0x80FFFFFF.toInt() else GLASS_FILL) else if (id == PaletteStore.OLED) 0xFF161618.toInt() else blend(blend(card, text, if (!isLight && luminance(card) < 0.005) 0.09f else 0f), accent, if (isLight) 0.05f else 0.08f)",
    )
    _replace_once(
        root,
        pal_rel,
        "    val tonal get() = if (glass) withAlpha(accent, 0.4f) else blend(container, accent, if (isLight) 0.18f else 0.28f)",
        "    val tonal get() = if (glass) withAlpha(accent, 0.4f) else if (id == PaletteStore.OLED) 0xFF242428.toInt() else blend(container, accent, if (isLight) 0.18f else 0.28f)",
    )
    _replace_once(
        root,
        pal_rel,
        "    fun wallpaper(c: Context) = wallpaperSupported() && prefs(c).getBoolean(KEY_WALLPAPER, false)",
        "    fun wallpaper(c: Context) = false",
    )
    _replace_once(
        root,
        pal_rel,
        "        p.edit().putString(KEY_ACTIVE, OLED).putBoolean(KEY_AUTO, true).putBoolean(KEY_WALLPAPER, true).apply()",
        "        p.edit().putString(KEY_ACTIVE, OLED).putBoolean(KEY_AUTO, false).putBoolean(KEY_WALLPAPER, false).apply()",
    )

    # 2. Update Theme.App.OLED tokens in themes.xml and strip @font/doto globally
    themes_rel = "app/src/main/res/values/themes.xml"
    _replace_once(
        root,
        themes_rel,
        """    <style name="Theme.App.OLED" parent="Theme.App.Base">
        <item name="appColorBg">#000000</item>
        <item name="appColorCard">#000000</item>
        <item name="appColorAccent">#D71920</item>
        <item name="appColorTextPrimary">#FFFFFF</item>
        <item name="appColorTextSecondary">#9B9B9B</item>
        <item name="appColorOutline">#2E2E30</item>
    </style>""",
        """    <style name="Theme.App.OLED" parent="Theme.App.Base">
        <item name="appColorBg">#000000</item>
        <item name="appColorCard">#161618</item>
        <item name="appColorAccent">#2D82FF</item>
        <item name="appColorTextPrimary">#FFFFFF</item>
        <item name="appColorTextSecondary">#8E8E93</item>
        <item name="appColorOutline">#232327</item>
    </style>""",
    )
    themes_p = root / themes_rel
    themes_s = themes_p.read_text(encoding="utf-8")
    if "@font/doto" in themes_s:
        themes_p.write_text(themes_s.replace("@font/doto", "sans-serif-medium"), encoding="utf-8")

    # 3. Disable Nothing/Glass in ThemeRes.kt + style cards, dialogs, sheets, and selection fills
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/ThemeRes.kt"
    p = root / rel
    s = p.read_text(encoding="utf-8")
    old_false = "    fun nothing(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_NOTHING, false)"
    old_true = "    fun nothing(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_NOTHING, true)"
    if s.count(old_false) == 1:
        s = s.replace(old_false, "    fun nothing(context: Context) = false", 1)
    elif s.count(old_true) == 1:
        s = s.replace(old_true, "    fun nothing(context: Context) = false", 1)
    else:
        raise RuntimeError(f"{rel}: could not locate fun nothing(context: Context)")
    p.write_text(s, encoding="utf-8")
    _replace_once(
        root,
        rel,
        "    fun glass(context: Context) = material(context) &&",
        "    fun glass(context: Context) = false &&",
    )
    _replace_once(
        root,
        rel,
        """                paint.color = Palette.withAlpha(p.tonal, shown)
                canvas.drawRoundRect(box, r, r, paint)""",
        """                val selR = dp(context, 14f).toFloat()
                val selFill = if (p.id == PaletteStore.OLED) 0xFF242428.toInt() else p.tonal
                paint.color = Palette.withAlpha(selFill, shown)
                canvas.drawRoundRect(box, selR, selR, paint)""",
    )
    _replace_once(
        root,
        rel,
        """        else -> Segments(context)""",
        """        else -> card(context, 22f)""",
    )
    _replace_once(
        root,
        rel,
        """        // Material: a tonal surface, no outline.
        return shape(context, if (fill == null || fill == p.card) p.container else fill, null, radiusDp).apply {""",
        """        // Pure OLED card with subtle hairline border matching MainActivity cards 1:1.
        return shape(context, if (fill == null || fill == p.card) p.container else fill, p.outline, radiusDp, 1f).apply {""",
    )
    _replace_once(
        root,
        rel,
        """            else -> card(context, 28f)
        }
    }

    fun sheet(context: Context): Drawable = card(context, if (material(context)) 28f else 20f, topOnly = true, base = palette(context).background)""",
        """            else -> shape(context, p.container, 0xFF28282E.toInt(), 24f, 1f)
        }
    }

    fun sheet(context: Context): Drawable {
        val p = palette(context)
        return card(context, 24f, fill = p.container, topOnly = true, base = p.background)
    }""",
    )
    _replace_once(
        root,
        rel,
        """    fun quietPill(context: Context, radiusDp: Float): Drawable {
        val p = palette(context)
        return when {
            nothing(context) -> DotArt.Box(context, p.card, dotEdge(p), radiusDp)
            p.glass -> GlassDrawable(context, FULL, flat = true)
            else -> shape(context, p.tonal, null, FULL)
        }
    }""",
        """    fun quietPill(context: Context, radiusDp: Float): Drawable {
        val p = palette(context)
        return when {
            nothing(context) -> DotArt.Box(context, p.card, dotEdge(p), radiusDp)
            p.glass -> GlassDrawable(context, FULL, flat = true)
            else -> shape(context, p.tonal, 0xFF323239.toInt(), FULL, 1f)
        }
    }""",
    )

    # 4. Unify BottomSheetDialog CTA pills (crisp white primary pill + #242428 outlined secondary pill)
    bsd_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/BottomSheetDialog.kt"
    _replace_once(
        root,
        bsd_rel,
        """            setTextColor(if (main) ThemeRes.onFill(activity) else primary)
            background = if (main) ThemeRes.pill(activity, ThemeRes.palette(activity).accent, 18f) else ThemeRes.quietPill(activity, 18f)""",
        """            val oled = ThemeRes.palette(activity).id == PaletteStore.OLED
            setTextColor(if (main) (if (oled) 0xFF0A0A0A.toInt() else ThemeRes.onFill(activity)) else primary)
            background = if (main) ThemeRes.pill(activity, if (oled) 0xFFFFFFFF.toInt() else ThemeRes.palette(activity).accent, 999f) else ThemeRes.quietPill(activity, 999f)""",
    )

    # 5. Unify SettingRowFactory switches (solid Sony/Samsung pill switch everywhere!), dividers & headings
    srf_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/SettingRowFactory.kt"
    _replace_once(
        root,
        srf_rel,
        """    private fun styleMaterial(context: Context, sw: Switch) = sw.apply {
        val p = ThemeRes.palette(context)
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        val checkedState = intArrayOf(android.R.attr.state_checked)
        // Glass: a pale accent is darkened for the track, or the white thumb vanishes on it.
        val onTrack = if (p.glass && Palette.luminance(p.accent) > 0.45) Palette.blend(p.accent, android.graphics.Color.BLACK, 0.35f) else p.accent
        trackDrawable = android.graphics.drawable.StateListDrawable().apply {
            setEnterFadeDuration(160); setExitFadeDuration(160)
            // Glass: a tinted track and a white thumb that keeps its size, as the system's own glass switch.
            addState(checkedState, ThemeRes.shape(context, onTrack, null, ThemeRes.FULL).apply { setSize(dp(52f), dp(32f)) })
            addState(intArrayOf(), (if (p.glass) ThemeRes.shape(context, if (p.glassLight) 0x3314152B else 0x4D0A0A28, p.outline, ThemeRes.FULL, 1f)
                else ThemeRes.shape(context, p.container, p.textSecondary, ThemeRes.FULL, 2f)).apply { setSize(dp(52f), dp(32f)) })
        }
        // A plain disc with no padding: Switch shifts a thumb outward by its padding (an inset
        // drawable's knob passed the track's end). The box is half the track wide, as Switch makes
        // itself twice the thumb's width; the disc's centre is 16dp from the track end it sits at.
        // One thumb for both states, drawn from where the Switch's own animation has put its box: the disc glides
        // from 16dp to 36dp, grows and changes colour on the way (so a toggle animates, not snaps).
        val off = if (p.glass) android.graphics.Color.WHITE else p.textSecondary
        val on = if (p.glass) android.graphics.Color.WHITE else p.onAccent
        val offR = if (p.glass) 13f else 8f
        val onR = if (p.glass) 13f else 12f
        thumbDrawable = object : android.graphics.drawable.Drawable() {
            private val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
            private val shade = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
            private var waiting = false
            private var stretch = 0f
            private var anim: android.animation.ValueAnimator? = null
            override fun isStateful() = true
            override fun onStateChange(state: IntArray): Boolean {
                val wait = android.R.attr.state_activated in state
                if (wait == waiting) return false
                waiting = wait
                anim?.cancel()
                anim = android.animation.ValueAnimator.ofFloat(stretch, if (wait) dp(8f).toFloat() else 0f).apply {
                    duration = Motion.STANDARD_MS
                    interpolator = Motion.STANDARD
                    addUpdateListener { stretch = it.animatedValue as Float; invalidateSelf() }
                    start()
                }
                return true
            }
            override fun draw(c: android.graphics.Canvas) {
                val host = callback as? View
                val pad = host?.paddingLeft ?: 0
                // From the left edge; right to left, "on" is the left side.
                val at = ((bounds.left - pad) / dp(26f).toFloat()).coerceIn(0f, 1f)
                val t = if (host?.layoutDirection == View.LAYOUT_DIRECTION_RTL) 1f - at else at
                val cx = pad + dp(16f) + at * dp(20f)
                val cy = bounds.exactCenterY()
                val r = dp(offR + (onR - offR) * t).toFloat()
                if (p.glass) {
                    shade.shader = android.graphics.RadialGradient(cx, cy + dp(1.5f), r + dp(5f),
                        intArrayOf(0x4D000000, 0x4D000000, 0), floatArrayOf(0f, r / (r + dp(5f)), 1f), android.graphics.Shader.TileMode.CLAMP)
                    c.drawCircle(cx, cy + dp(1.5f), r + dp(5f), shade)
                }
                paint.color = androidx.core.graphics.ColorUtils.blendARGB(off, on, t)
                c.drawRoundRect(cx - r - stretch * at, cy - r, cx + r + stretch * (1f - at), cy + r, r, r, paint)
            }
            override fun getIntrinsicWidth() = dp(26f)
            override fun getIntrinsicHeight() = dp(32f)
            override fun setAlpha(alpha: Int) { paint.alpha = alpha }
            override fun setColorFilter(cf: android.graphics.ColorFilter?) { paint.colorFilter = cf }
            @Deprecated("Deprecated in Java")
            override fun getOpacity() = android.graphics.PixelFormat.TRANSLUCENT
        }
        thumbTintList = null
        trackTintList = null
        switchMinWidth = dp(52f)
    }""",
        """    private fun styleMaterial(context: Context, sw: Switch) = sw.apply {
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        showText = false
        splitTrack = false
        trackDrawable = context.getDrawable(R.drawable.air7_switch_track_blue)
        thumbDrawable = context.getDrawable(R.drawable.air7_switch_thumb)
        thumbTintList = null
        trackTintList = null
        switchMinWidth = dp(52f)
    }""",
    )
    _replace_once(
        root,
        srf_rel,
        """        if (ThemeRes.material(context)) {
            // Material style: no line. A 2dp gap between the row tiles ([ThemeRes.Segments]).
            layoutParams = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, ThemeRes.dp(context, 2f))
            tag = GAP_TAG
            return@apply
        }""",
        """        if (ThemeRes.material(context)) {
            layoutParams = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, ThemeRes.dp(context, 1f).coerceAtLeast(1))
                .apply { marginStart = ThemeRes.dp(context, 18f); marginEnd = marginStart }
            setBackgroundColor(0xFF232327.toInt())
            return@apply
        }""",
    )
    _replace_once(
        root,
        srf_rel,
        """        setTextSize(TypedValue.COMPLEX_UNIT_SP, if (ThemeRes.glass(context)) 32f else if (ThemeRes.material(context)) 30f else 26f)""",
        """        setTextSize(TypedValue.COMPLEX_UNIT_SP, 24f)""",
    )
    _replace_once(
        root,
        srf_rel,
        """        val material = ThemeRes.material(context)
        setTextColor(ThemeRes.color(context, if (material) R.attr.appColorAccent else R.attr.appColorTextSecondary))
        if (material) typeface = ThemeRes.medium(context)
        textSize = 14f""",
        """        setTextColor(0xFF8E8E93.toInt())
        typeface = ThemeRes.medium(context)
        textSize = 13.5f""",
    )

    # 6. Unify AncSegmentedView textOnly segmented control (Left | Right tabs in GestureActivity & EqActivity)
    seg_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/AncSegmentedView.kt"
    _replace_once(
        root,
        seg_rel,
        """        val n = labels.size
        val gap = dp(4f)
        val segW = (width - gap * (n - 1)) / n
        val idle = Palette.blend(p.container, p.text, 0.08f)
        val textOnly = icons.isEmpty()
        fitLabels(if (textOnly) segW - dp(12f) else segW)
        for (i in 0 until n) {
            val fill = fillMixes[i].coerceIn(0f, 1f)
            val color = colorMixes[i].coerceIn(0f, 1f)
            val left = i * (segW + gap)
            val cx = left + segW / 2
            val h = if (textOnly) height.toFloat() else dp(52f)
            val radius: Float
            if (textOnly) {
                box.set(left, 0f, left + segW, h)
                radius = dp(12f) + (h / 2 - dp(12f)) * fill
            } else {
                val half = minOf(dp(26f) + dp(6f) * fill, segW / 2)
                box.set(cx - half, 0f, cx + half, h)
                radius = dp(26f) - dp(10f) * fill
            }
            trackPaint.color = Palette.blend(idle, if (textOnly) p.tonal else p.accent, fill)
            canvas.drawRoundRect(box, radius, radius, trackPaint)""",
        """        val n = labels.size
        val textOnly = icons.isEmpty()
        if (textOnly) {
            val pad = dp(4f)
            box.set(0f, 0f, width.toFloat(), height.toFloat())
            trackPaint.color = 0xFF0D0D0F.toInt()
            canvas.drawRoundRect(box, dp(14f), dp(14f), trackPaint)
            strokePaint.style = Paint.Style.STROKE
            strokePaint.strokeWidth = dp(1f)
            strokePaint.color = 0xFF232327.toInt()
            box.inset(dp(0.5f), dp(0.5f))
            canvas.drawRoundRect(box, dp(14f), dp(14f), strokePaint)
            val segW = (width - pad * 2) / n
            fitLabels(segW - dp(12f))
            for (i in 0 until n) {
                val fill = fillMixes[i].coerceIn(0f, 1f)
                val color = colorMixes[i].coerceIn(0f, 1f)
                val left = pad + i * segW
                val cx = left + segW / 2
                box.set(left, pad, left + segW, height - pad)
                trackPaint.color = Palette.withAlpha(0xFF2A2A2F.toInt(), fill)
                if (fill > 0.01f) canvas.drawRoundRect(box, dp(10f), dp(10f), trackPaint)
                if (i == pressIndex && pressLevel > 0f) {
                    pressPaint.color = Palette.withAlpha(p.text, 0.12f * pressLevel)
                    canvas.drawRoundRect(box, dp(10f), dp(10f), pressPaint)
                }
                textPaint.color = Palette.blend(0xFF8E8E93.toInt(), 0xFFFFFFFF.toInt(), color)
                canvas.drawText(labels[i], cx, (height + capBounds.height()) / 2f, textPaint)
            }
            return
        }
        val gap = dp(4f)
        val segW = (width - gap * (n - 1)) / n
        val idle = Palette.blend(p.container, p.text, 0.08f)
        fitLabels(segW)
        for (i in 0 until n) {
            val fill = fillMixes[i].coerceIn(0f, 1f)
            val color = colorMixes[i].coerceIn(0f, 1f)
            val left = i * (segW + gap)
            val cx = left + segW / 2
            val h = dp(52f)
            val half = minOf(dp(26f) + dp(6f) * fill, segW / 2)
            box.set(cx - half, 0f, cx + half, h)
            val radius = dp(26f) - dp(10f) * fill
            trackPaint.color = Palette.blend(idle, p.accent, fill)
            canvas.drawRoundRect(box, radius, radius, trackPaint)""",
    )


def _patch_main_activity(root: Path) -> None:
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"

    # Keep Connected subtitle cleanly as "Connected · Active" (matching website & Samsung reference)
    _replace_once(
        root,
        rel,
        """            state.connected -> (listOf("Connected") + levels).joinToString(" · ")""",
        """            state.connected -> "Connected · Active\"""",
    )

    # Wire bottom navigation tabs, power button, EQ rotary dial, L/R Touch Sensor cards,
    # real Air7 feature switches, Find My Earbuds, Fit Test, Dual Device & Settings row.
    _replace_once(
        root,
        rel,
        """        findViewById<View>(R.id.btnControls).setOnClickListener {
            controlsPanel.visibility = View.VISIBLE
        }""",
        """        findViewById<View>(R.id.btnControls).setOnClickListener {
            startActivity(Intent(this, GestureActivity::class.java))
        }
        setupAir7OledTabsAndControls()""",
    )

    # Wire live battery proportional bars, green/amber/red thresholds, and status dot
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
            if (state.leftBattery >= 0) "${state.leftBattery}%" else "--"
        findViewById<TextView>(R.id.air7PctCase)?.text =
            if (state.caseBattery >= 0) "${state.caseBattery}%" else "--"
        findViewById<TextView>(R.id.air7PctRight)?.text =
            if (state.rightBattery >= 0) "${state.rightBattery}%" else "--"
        fun paintBar(viewId: Int, pct: Int) {
            val bar = findViewById<View>(viewId) ?: return
            val clamped = if (state.connected && pct >= 0) pct.coerceIn(0, 100) else 0
            bar.pivotX = 0f
            bar.scaleX = clamped / 100f
            val color = when {
                pct < 0 -> android.graphics.Color.rgb(58, 58, 64)
                pct <= 20 -> android.graphics.Color.rgb(217, 48, 37)
                pct <= 50 -> android.graphics.Color.rgb(234, 179, 8)
                else -> android.graphics.Color.rgb(22, 199, 94)
            }
            bar.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.RECTANGLE
                cornerRadius = 999f
                setColor(color)
            }
        }
        paintBar(R.id.air7BarLeft, state.leftBattery)
        paintBar(R.id.air7BarCase, state.caseBattery)
        paintBar(R.id.air7BarRight, state.rightBattery)
        findViewById<View>(R.id.air7StatusDot)?.setBackgroundResource(
            if (state.connected) R.drawable.air7_dot_online else R.drawable.air7_dot_offline
        )
        findViewById<TextView>(R.id.deviceStatus)?.text =
            if (state.connected) "Connected · Active" else "Disconnected"
        findViewById<ImageButton>(R.id.air7PowerBtn)?.setColorFilter(
            if (state.connected) android.graphics.Color.WHITE else android.graphics.Color.rgb(255, 107, 97)
        )""",
    )

    # Keep OLED dark surfaces and clean solid white/dark colors regardless of light/dark setting
    _replace_once(
        root,
        rel,
        """        val connectCardFill = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.rgb(25, 25, 25)
        findViewById<View>(R.id.bluetoothCard).background = connectSurface(connectCardFill, 25f)
        batteryCard.background = connectSurface(connectCardFill, 25f)
        styleConnectDeviceHeader()
        ancRow.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)""",
        """        val connectCardFill = android.graphics.Color.rgb(22, 22, 24)
        val oledText = android.graphics.Color.WHITE
        val oledSub = android.graphics.Color.rgb(142, 142, 147)
        window.decorView.setBackgroundColor(android.graphics.Color.BLACK)
        findViewById<View>(R.id.mainLayout)?.setBackgroundColor(android.graphics.Color.BLACK)
        findViewById<View>(R.id.bluetoothCard).background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)
        batteryCard.setBackgroundResource(R.drawable.air7_oled_card)
        findViewById<View>(R.id.connectContent).setBackgroundResource(R.drawable.air7_oled_card)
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
        """        findViewById<TextView>(R.id.connectTitle).setTextColor(oledText)
        findViewById<TextView>(R.id.deviceNameText).setTextColor(oledText)
        findViewById<TextView>(R.id.bluetoothLabel).setTextColor(oledText)
        findViewById<TextView>(R.id.bluetoothStateText).setTextColor(oledSub)
        findViewById<TextView>(R.id.deviceStatus).setTextColor(oledSub)
        findViewById<TextView>(R.id.ancTitle).setTextColor(oledText)""",
    )

    _replace_once(
        root,
        rel,
        """            val thumbChecked = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
            val thumbOff = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.LTGRAY
            val trackChecked = if (p.isLight) android.graphics.Color.BLACK else android.graphics.Color.WHITE
            val trackOff = if (p.isLight) android.graphics.Color.LTGRAY else android.graphics.Color.DKGRAY
            thumbTintList = android.content.res.ColorStateList(states, intArrayOf(thumbChecked, thumbOff))
            trackTintList = android.content.res.ColorStateList(states, intArrayOf(trackChecked, trackOff))""",
        """            thumbTintList = null
            trackTintList = null""",
    )

    # 3-Node Connected Rail active/inactive painting (solid white glowing circle + crisp outline)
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
        val idleFill = android.graphics.Color.rgb(13, 13, 15)
        val selectedIcon = android.graphics.Color.rgb(10, 10, 12)
        val idleIcon = android.graphics.Color.rgb(142, 142, 147)""",
    )

    _replace_once(
        root,
        rel,
        """            button.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (selected) selectedFill else idleFill)
            }
            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
        """            button.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (selected) selectedFill else idleFill)
                if (!selected) setStroke(ThemeRes.dp(this@MainActivity, 1f), android.graphics.Color.rgb(44, 44, 50))
            }
            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = if (selected) android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL) else android.graphics.Typeface.DEFAULT
            }""",
    )

    # Segmented 4-level ANC Strength Bar — exact match to website (NO blank ovals!)
    _replace_once(
        root,
        rel,
        """        val activeBar = if (p.isLight) android.graphics.Color.rgb(93, 93, 93)
            else android.graphics.Color.rgb(235, 235, 235)
        val idleBar = if (p.isLight) android.graphics.Color.rgb(224, 224, 224)
            else android.graphics.Color.rgb(63, 63, 63)""",
        """        val activeBar = android.graphics.Color.rgb(42, 42, 47)
        val idleBar = android.graphics.Color.TRANSPARENT""",
    )

    _replace_once(
        root,
        rel,
        """                cornerRadius = ThemeRes.dp(this@MainActivity, 20f).toFloat()
                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }""",
        """                cornerRadius = ThemeRes.dp(this@MainActivity, 10f).toFloat()
                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            }""",
    )

    # Keep clean settings overflow icon untinted by ThemeRes dot icon wrapper
    _replace_once(
        root,
        rel,
        "        btnSettings.setImageDrawable(ThemeRes.tint(this, R.drawable.ic_settings_cog, headerIcon))",
        "        btnSettings.setImageResource(R.drawable.ic_air7_more_vert)\n        btnSettings.setColorFilter(android.graphics.Color.WHITE)",
    )

    # Inject live state sync inside onFeatureStates so every new Air7 toggle stays truthful
    _replace_once(
        root,
        rel,
        """        states[Feature.BASSWAVE]?.let { v ->
            bassSwitch?.let { setSwitchFromBuds(it, v == 1) }
        }
    }""",
        """        states[Feature.BASSWAVE]?.let { v ->
            bassSwitch?.let { setSwitchFromBuds(it, v == 1) }
        }
        syncAir7CustomSwitches(states)
    }""",
    )

    # Keep EqDialView synced on eq state updates
    _replace_once(
        root,
        rel,
        """    override fun onEqState() {
        val bassValue = manager.featureStates[Feature.BASSWAVE] ?: return
        bassSwitch?.let { setSwitchFromBuds(it, bassValue == 1) }
    }""",
        """    override fun onEqState() {
        val bassValue = manager.featureStates[Feature.BASSWAVE]
        if (bassValue != null) bassSwitch?.let { setSwitchFromBuds(it, bassValue == 1) }
        if (::manager.isInitialized) paintAir7EqDial(manager.eqCurrent)
    }""",
    )

    # Add our helper methods cleanly right inside MainActivity class body
    helper_methods = """
    private var air7Syncing = false
    private var air7FitSheet: FitTestSheet? = null

    override fun onFitResult(left: Int, right: Int) {
        air7FitSheet?.result(left, right)
    }

    private fun setupAir7OledTabsAndControls() {
        // Power icon acts as clean connect/disconnect toggle
        findViewById<ImageButton>(R.id.air7PowerBtn)?.setOnClickListener {
            val connected = lastConnShown == true
            if (connected) {
                ConfirmDialog.show(
                    this, getString(R.string.disconnect_title, deviceNameText.text),
                    getString(R.string.disconnect_body), getString(R.string.conn_action_disconnect)
                ) { toggleConnection(true) }
            } else connectAirbuds()
        }

        // Bottom Navigation Bar (Sound | System | Status)
        fun selectTab(index: Int) {
            val pages = listOf(R.id.tabSound, R.id.tabSystem, R.id.tabStatus)
            val pills = listOf(R.id.navSoundPill, R.id.navSystemPill, R.id.navStatusPill)
            val icons = listOf(R.id.navSoundIcon, R.id.navSystemIcon, R.id.navStatusIcon)
            val labels = listOf(R.id.navSoundLabel, R.id.navSystemLabel, R.id.navStatusLabel)
            pages.forEachIndexed { i, id ->
                findViewById<View>(id)?.visibility = if (i == index) View.VISIBLE else View.GONE
            }
            pills.forEachIndexed { i, id ->
                val v = findViewById<View>(id) ?: return@forEachIndexed
                if (i == index) v.setBackgroundResource(R.drawable.air7_nav_pill_active)
                else v.background = null
            }
            icons.forEachIndexed { i, id ->
                findViewById<ImageView>(id)?.setColorFilter(
                    if (i == index) android.graphics.Color.WHITE else android.graphics.Color.rgb(124, 124, 130)
                )
            }
            labels.forEachIndexed { i, id ->
                findViewById<TextView>(id)?.setTextColor(
                    if (i == index) android.graphics.Color.WHITE else android.graphics.Color.rgb(124, 124, 130)
                )
            }
            findViewById<android.widget.ScrollView>(R.id.mainScroll)?.scrollTo(0, 0)
        }
        findViewById<View>(R.id.navSound)?.setOnClickListener { selectTab(0) }
        findViewById<View>(R.id.navSystem)?.setOnClickListener { selectTab(1) }
        findViewById<View>(R.id.navStatus)?.setOnClickListener { selectTab(2) }
        selectTab(0)

        // Equalizer Rotary Dial (real Air7 preset IDs: 101 Original, 102 Clear, 103 Serenade, 104 Pure Bass)
        findViewById<View>(R.id.air7EqDial)?.setOnClickListener {
            startActivity(Intent(this, EqActivity::class.java))
        }
        fun bindEqPreset(viewId: Int, modeId: Int?) {
            findViewById<View>(viewId)?.setOnClickListener {
                if (modeId == null) {
                    startActivity(Intent(this, EqActivity::class.java))
                } else {
                    runWhenConnected {
                        manager.selectBuiltInEq(modeId)
                        paintAir7EqDial(modeId)
                    }
                }
            }
        }
        bindEqPreset(R.id.eqPresetOriginal, 101)
        bindEqPreset(R.id.eqPresetClear, 102)
        bindEqPreset(R.id.eqPresetSerenade, 103)
        bindEqPreset(R.id.eqPresetBass, 104)
        bindEqPreset(R.id.eqPresetCustom, null)
        paintAir7EqDial(103, animate = false)

        // L/R Touch Sensor cards (highlight selected side in crisp red + launch real GestureActivity)
        findViewById<View>(R.id.air7CardLeft)?.setOnClickListener {
            findViewById<View>(R.id.air7CardLeft)?.setBackgroundResource(R.drawable.air7_oled_card_red)
            findViewById<View>(R.id.air7CardRight)?.setBackgroundResource(R.drawable.air7_oled_card_sm)
            startActivity(Intent(this, GestureActivity::class.java))
        }
        findViewById<View>(R.id.air7CardRight)?.setOnClickListener {
            findViewById<View>(R.id.air7CardLeft)?.setBackgroundResource(R.drawable.air7_oled_card_sm)
            findViewById<View>(R.id.air7CardRight)?.setBackgroundResource(R.drawable.air7_oled_card_red)
            startActivity(Intent(this, GestureActivity::class.java))
        }

        // Bind real Air7 feature switches
        fun bindSwitch(id: Int, onChange: (Boolean) -> Unit) {
            findViewById<Switch>(id)?.apply {
                thumbTintList = null
                trackTintList = null
                setOnCheckedChangeListener { _, checked ->
                    if (!air7Syncing) runWhenConnected { onChange(checked) }
                }
            }
        }
        bindSwitch(R.id.air7WindSwitch) { on -> manager.setFeature(Feature.WIND_NOISE, on) }
        bindSwitch(R.id.air7SpatialSwitch) { on -> setSpatial(if (on) 1 else 0) }
        bindSwitch(R.id.air7GoldenSwitch) { on -> manager.setFeature(Feature.GOLDEN_SOUND, on) }
        bindSwitch(R.id.air7VolumeSwitch) { on -> manager.setFeature(Feature.VOCAL_ENHANCE, on) }
        bindSwitch(R.id.air7WearSwitch) { on -> manager.setFeature(Feature.AUTO_PLAY_PAUSE, on) }
        bindSwitch(R.id.air7GameSwitch) { on -> toggleGameMode(on) }
        bindSwitch(R.id.air7AutoAnswerSwitch) { on -> manager.setFeature(Feature.AUTO_ANSWER, on) }
        bindSwitch(R.id.air7HiresSwitch) { on -> manager.setFeature(Feature.HIRES_CODEC, on) }

        // Status tab utilities (real QuickBuds sheets & activities)
        findViewById<View>(R.id.air7BtnFind)?.setOnClickListener {
            runWhenConnected {
                FindBudsSheet(this) { on -> manager.setFindTone(on) }.show()
            }
        }
        findViewById<View>(R.id.air7BtnFitTest)?.setOnClickListener {
            runWhenConnected {
                air7FitSheet = FitTestSheet(this) { on -> manager.fitTest(on) }.also { it.show() }
            }
        }
        findViewById<View>(R.id.air7BtnDual)?.setOnClickListener {
            startActivity(Intent(this, DualDeviceActivity::class.java))
        }
        findViewById<View>(R.id.air7BtnSettingsRow)?.setOnClickListener {
            startActivity(Intent(this, SettingsActivity::class.java))
        }
    }

    private fun paintAir7EqDial(presetId: Int?, animate: Boolean = true) {
        val dial = findViewById<EqDialView>(R.id.air7EqDial) ?: return
        val activeBlue = android.graphics.Color.rgb(77, 151, 255)
        val idleGray = android.graphics.Color.rgb(142, 142, 147)
        val (angle, desc, activeId) = when (presetId) {
            101 -> Triple(-116f, "Flat reference curve for the 12.4mm titanium driver.", R.id.eqPresetOriginal)
            102 -> Triple(-64f, "Articulate upper midrange for podcasts and acoustic vocals.", R.id.eqPresetClear)
            104 -> Triple(-146f, "Elevated sub-bass and low-end punch for energetic tracks.", R.id.eqPresetBass)
            103, null -> Triple(-90f, "Balanced studio tuning with warm midrange presence.", R.id.eqPresetSerenade)
            else -> Triple(-34f, "Custom 6-band curve active · tap ••• to fine-tune.", R.id.eqPresetCustom)
        }
        dial.setAngleDeg(angle, animate)
        findViewById<TextView>(R.id.air7EqDesc)?.text = desc
        listOf(
            R.id.eqPresetOriginal, R.id.eqPresetSerenade, R.id.eqPresetClear,
            R.id.eqPresetBass, R.id.eqPresetCustom
        ).forEach { id ->
            findViewById<TextView>(id)?.setTextColor(if (id == activeId) activeBlue else idleGray)
        }
    }

    private fun syncAir7CustomSwitches(states: Map<Int, Int>) {
        air7Syncing = true
        try {
            states[Feature.WIND_NOISE]?.let { findViewById<Switch>(R.id.air7WindSwitch)?.isChecked = it == 1 }
            states[Feature.SPATIAL_SOUND]?.let { findViewById<Switch>(R.id.air7SpatialSwitch)?.isChecked = it == 1 }
            states[Feature.GOLDEN_SOUND]?.let { findViewById<Switch>(R.id.air7GoldenSwitch)?.isChecked = it == 1 }
            states[Feature.VOCAL_ENHANCE]?.let { findViewById<Switch>(R.id.air7VolumeSwitch)?.isChecked = it == 1 }
            states[Feature.AUTO_PLAY_PAUSE]?.let { findViewById<Switch>(R.id.air7WearSwitch)?.isChecked = it == 1 }
            states[Capabilities.gameModeId(this)]?.let { findViewById<Switch>(R.id.air7GameSwitch)?.isChecked = it == 1 }
            states[Feature.AUTO_ANSWER]?.let { findViewById<Switch>(R.id.air7AutoAnswerSwitch)?.isChecked = it == 1 }
            states[Feature.HIRES_CODEC]?.let { findViewById<Switch>(R.id.air7HiresSwitch)?.isChecked = it == 1 }
            if (::manager.isInitialized) {
                manager.codec?.let { c ->
                    findViewById<TextView>(R.id.air7CodecLabel)?.text = "Active codec: ${codecName(c)}"
                }
            }
        } finally {
            air7Syncing = false
        }
    }
"""
    _replace_once(
        root,
        rel,
        "    private var levelsOpen = false",
        helper_methods + "\n    private var levelsOpen = false",
    )


def apply(root: Path) -> None:
    assets_dir = Path(__file__).resolve().parent / "assets"
    _copy_assets(root, assets_dir)
    _write_drawables(root)
    _write_eq_dial_view(root)
    _write_activity_main_xml(root)
    _patch_theme_res(root)
    _patch_main_activity(root)

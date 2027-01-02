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
        "buds_air7_titan_pair.png",
        "buds_air7_titan_left.png",
        "buds_air7_titan_right.png",
        "buds_air7_titan_case_open.png",
        "buds_air7_titan_case_closed.png",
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
        "ic_air7_back": '<path android:strokeColor="#FFFFFFFF" android:strokeWidth="2.0" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M15,18l-6,-6l6,-6"/>',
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


def _write_samsung_switch_kt(root: Path) -> None:
    """Exact Samsung One UI toggle track & thumb drawn in fixed dp coordinates (zero stretch distortion)."""
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/SamsungSwitch.kt",
        """package com.spizganed.quickbuds.ui

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorFilter
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.RectF
import android.graphics.drawable.Drawable
import android.widget.Switch

class SamsungSwitchTrackDrawable(
    context: Context,
    private val onColor: Int
) : Drawable() {

    private val d = context.resources.displayMetrics.density
    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val markPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val rect = RectF()
    private var checked = false

    private fun dp(v: Float): Float = v * d

    override fun isStateful(): Boolean = true

    override fun onStateChange(state: IntArray): Boolean {
        val next = android.R.attr.state_checked in state
        if (next == checked) return false
        checked = next
        invalidateSelf()
        return true
    }

    override fun draw(canvas: Canvas) {
        val cy = bounds.exactCenterY()
        val w = maxOf(bounds.width().toFloat(), dp(52f))
        val h = dp(28f)
        val left = bounds.exactCenterX() - w / 2f
        val right = left + w
        val top = cy - h / 2f
        val bottom = cy + h / 2f
        val radius = h / 2f

        rect.set(left, top, right, bottom)
        fillPaint.style = Paint.Style.FILL
        fillPaint.color = if (checked) onColor else Color.rgb(44, 44, 48)
        canvas.drawRoundRect(rect, radius, radius, fillPaint)

        if (checked) {
            markPaint.style = Paint.Style.FILL
            markPaint.color = Color.argb(238, 255, 255, 255)
            val barW = dp(1.8f)
            val barH = dp(9.5f)
            val barX = left + dp(11.5f)
            rect.set(barX - barW / 2f, cy - barH / 2f, barX + barW / 2f, cy + barH / 2f)
            canvas.drawRoundRect(rect, barW / 2f, barW / 2f, markPaint)
        } else {
            markPaint.style = Paint.Style.STROKE
            markPaint.strokeWidth = dp(1.5f)
            markPaint.color = Color.argb(120, 255, 255, 255)
            canvas.drawCircle(right - dp(12.0f), cy, dp(3.7f), markPaint)
        }
    }

    override fun getIntrinsicWidth(): Int = (52f * d).toInt()
    override fun getIntrinsicHeight(): Int = (28f * d).toInt()
    override fun setAlpha(alpha: Int) { fillPaint.alpha = alpha; markPaint.alpha = alpha }
    override fun setColorFilter(cf: ColorFilter?) { fillPaint.colorFilter = cf; markPaint.colorFilter = cf }
    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}

class SamsungSwitchThumbDrawable(context: Context) : Drawable() {
    private val d = context.resources.displayMetrics.density
    private val shadowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(72, 0, 0, 0)
        style = Paint.Style.FILL
    }
    private val thumbPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        style = Paint.Style.FILL
    }

    private fun dp(v: Float): Float = v * d

    override fun draw(canvas: Canvas) {
        val cx = bounds.exactCenterX()
        val cy = bounds.exactCenterY()
        val r = dp(11f)
        canvas.drawCircle(cx, cy + dp(0.8f), r + dp(0.6f), shadowPaint)
        canvas.drawCircle(cx, cy, r, thumbPaint)
    }

    override fun getIntrinsicWidth(): Int = (28f * d).toInt()
    override fun getIntrinsicHeight(): Int = (28f * d).toInt()
    override fun setAlpha(alpha: Int) { thumbPaint.alpha = alpha }
    override fun setColorFilter(cf: ColorFilter?) { thumbPaint.colorFilter = cf }
    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}

fun Switch.applySamsungStyle(onColor: Int = Color.rgb(45, 130, 255)) {
    showText = false
    splitTrack = false
    trackDrawable = SamsungSwitchTrackDrawable(context, onColor)
    thumbDrawable = SamsungSwitchThumbDrawable(context)
    thumbTintList = null
    trackTintList = null
    background = null
    switchMinWidth = (52f * resources.displayMetrics.density).toInt()
    minWidth = switchMinWidth
    minimumHeight = (32f * resources.displayMetrics.density).toInt()
}
""",
    )


def _write_air7_color_store_kt(root: Path) -> None:
    """Tracks each Air7 pair by Bluetooth MAC address & alias (Pine Green vs Titanium Grey)."""
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/Air7ColorStore.kt",
        """package com.spizganed.quickbuds.ui

import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.content.Context
import android.os.Build
import com.spizganed.quickbuds.R
import com.spizganed.quickbuds.bluetooth.BudsDevice

object Air7ColorStore {
    const val COLOR_GREEN = "green"
    const val COLOR_TITAN = "titan"

    private const val PREFS = "Air7PairAppearance"
    private const val KEY_ACTIVE_MAC = "active_mac"
    private const val KEY_KNOWN_MACS = "known_macs"
    private const val KEY_GLOBAL_COLOR = "global_color"
    private const val PREFIX_COLOR = "mac_color_"
    private const val PREFIX_ALIAS = "mac_alias_"

    data class PairInfo(
        val mac: String,
        val alias: String,
        val color: String
    )

    private fun prefs(c: Context) = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    @SuppressLint("MissingPermission")
    fun deviceAlias(device: BluetoothDevice?): String? {
        if (device == null) return null
        return runCatching {
            val a = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) device.alias else null
            a?.takeIf { it.isNotBlank() } ?: device.name?.takeIf { it.isNotBlank() }
        }.getOrNull()
    }

    private fun inferColorFromName(name: String?): String? {
        val n = name?.lowercase().orEmpty()
        return when {
            n.contains("titan") || n.contains("grey") || n.contains("gray") ||
                n.contains("silver") || n.contains("sliver") || n.contains("black") ||
                n.contains("dark") -> COLOR_TITAN
            n.contains("green") || n.contains("pine") || n.contains("moss") ||
                n.contains("mint") -> COLOR_GREEN
            else -> null
        }
    }

    fun normalizeMac(mac: String?): String? = mac?.trim()?.uppercase()?.takeIf { it.isNotEmpty() }

    fun knownMacs(c: Context): List<String> {
        val saved = prefs(c).getString(KEY_KNOWN_MACS, "")?.split(",")
            ?.mapNotNull { normalizeMac(it) }.orEmpty()
        return saved.distinct()
    }

    private fun recordMac(c: Context, mac: String): List<String> {
        val list = (listOf(mac) + knownMacs(c)).distinct().take(6)
        prefs(c).edit().putString(KEY_KNOWN_MACS, list.joinToString(",")).apply()
        return list
    }

    @SuppressLint("MissingPermission")
    fun onDeviceSeen(c: Context, device: BluetoothDevice) {
        val mac = normalizeMac(device.address) ?: return
        val alias = deviceAlias(device)
        val p = prefs(c)
        val prior = knownMacs(c)
        val updatedList = recordMac(c, mac)
        val edit = p.edit().putString(KEY_ACTIVE_MAC, mac)
        if (!alias.isNullOrBlank()) edit.putString(PREFIX_ALIAS + mac, alias)
        if (!p.contains(PREFIX_COLOR + mac)) {
            val fromName = inferColorFromName(alias)
            val assigned = fromName ?: run {
                val otherMac = updatedList.firstOrNull { it != mac } ?: prior.firstOrNull { it != mac }
                val otherColor = otherMac?.let { p.getString(PREFIX_COLOR + it, null) }
                if (otherColor == COLOR_GREEN) COLOR_TITAN else COLOR_GREEN
            }
            edit.putString(PREFIX_COLOR + mac, assigned)
        }
        edit.apply()
    }

    fun activeMac(c: Context): String? {
        return normalizeMac(prefs(c).getString(KEY_ACTIVE_MAC, null))
            ?: normalizeMac(BudsDevice.savedAddress(c))
            ?: knownMacs(c).firstOrNull()
    }

    fun setActiveMac(c: Context, mac: String) {
        val norm = normalizeMac(mac) ?: return
        recordMac(c, norm)
        prefs(c).edit().putString(KEY_ACTIVE_MAC, norm).apply()
        c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE)
            .edit().putString("budsAddress", norm).apply()
    }

    fun colorFor(c: Context, mac: String? = activeMac(c)): String {
        val p = prefs(c)
        val norm = normalizeMac(mac)
        if (norm != null) {
            p.getString(PREFIX_COLOR + norm, null)?.let { return it }
            inferColorFromName(p.getString(PREFIX_ALIAS + norm, null))?.let { return it }
        }
        return p.getString(KEY_GLOBAL_COLOR, COLOR_GREEN) ?: COLOR_GREEN
    }

    fun setColor(c: Context, color: String, mac: String? = activeMac(c)) {
        val target = if (color == COLOR_TITAN) COLOR_TITAN else COLOR_GREEN
        val norm = normalizeMac(mac)
        val edit = prefs(c).edit().putString(KEY_GLOBAL_COLOR, target)
        if (norm != null) {
            recordMac(c, norm)
            edit.putString(PREFIX_COLOR + norm, target)
        }
        edit.apply()
    }

    fun displayTitle(c: Context, mac: String? = activeMac(c)): String {
        val norm = normalizeMac(mac)
        if (norm != null) {
            prefs(c).getString(PREFIX_ALIAS + norm, null)
                ?.takeIf { it.isNotBlank() }
                ?.let { return it }
        }
        return c.getString(R.string.default_device_name)
    }

    @SuppressLint("MissingPermission")
    fun knownPairs(c: Context): List<PairInfo> {
        runCatching {
            BudsDevice.candidates(c).forEach { dev ->
                val norm = normalizeMac(dev.address) ?: return@forEach
                val alias = deviceAlias(dev)
                val p = prefs(c)
                if (!p.contains(PREFIX_COLOR + norm)) {
                    onDeviceSeen(c, dev)
                } else if (!alias.isNullOrBlank() && p.getString(PREFIX_ALIAS + norm, null) != alias) {
                    p.edit().putString(PREFIX_ALIAS + norm, alias).apply()
                }
            }
        }
        val active = activeMac(c)
        val macs = ((if (active != null) listOf(active) else emptyList()) + knownMacs(c)).distinct()
        return macs.map { m ->
            PairInfo(
                mac = m,
                alias = displayTitle(c, m),
                color = colorFor(c, m)
            )
        }
    }

    fun isTitan(c: Context, mac: String? = activeMac(c)) = colorFor(c, mac) == COLOR_TITAN

    fun colorLabel(color: String): String =
        if (color == COLOR_TITAN) "Titanium Grey" else "Pine Green"

    fun pairDrawable(c: Context, mac: String? = activeMac(c)): Int =
        if (isTitan(c, mac)) R.drawable.buds_air7_titan_pair else R.drawable.buds_air7_pair

    fun leftDrawable(c: Context, mac: String? = activeMac(c)): Int =
        if (isTitan(c, mac)) R.drawable.buds_air7_titan_left else R.drawable.buds_air7_left

    fun rightDrawable(c: Context, mac: String? = activeMac(c)): Int =
        if (isTitan(c, mac)) R.drawable.buds_air7_titan_right else R.drawable.buds_air7_right

    fun caseOpenDrawable(c: Context, mac: String? = activeMac(c)): Int =
        if (isTitan(c, mac)) R.drawable.buds_air7_titan_case_open else R.drawable.buds_air7_case_open

    fun caseClosedDrawable(c: Context, mac: String? = activeMac(c)): Int =
        if (isTitan(c, mac)) R.drawable.buds_air7_titan_case_closed else R.drawable.buds_air7_case_closed
}
""",
    )


def _write_notification_renderer_kt(root: Path) -> None:
    """Writes Fast-Pair-style notification_battery.xml & anti-aliased bitmap renderer."""
    _write(
        root,
        "app/src/main/res/layout/notification_battery.xml",
        """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingTop="2dp"
    android:paddingBottom="4dp">

    <TextView
        android:id="@+id/n_title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginBottom="10dp"
        android:ellipsize="end"
        android:fontFamily="sans-serif-medium"
        android:singleLine="true"
        android:textAppearance="@android:style/TextAppearance.Material.Notification.Title"
        android:textSize="15sp"
        android:textStyle="bold" />

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <LinearLayout
            android:id="@+id/n_col_l"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center_horizontal"
            android:orientation="vertical">

            <ImageView
                android:id="@+id/n_ring_l"
                android:layout_width="56dp"
                android:layout_height="56dp"
                android:contentDescription="Left earbud" />

            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:gravity="center_vertical"
                android:orientation="horizontal">

                <ImageView
                    android:id="@+id/n_batt_l"
                    android:layout_width="11dp"
                    android:layout_height="15dp"
                    android:contentDescription="@null" />

                <TextView
                    android:id="@+id/n_pct_l"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="4dp"
                    android:textAppearance="@android:style/TextAppearance.Material.Notification.Title"
                    android:textSize="13.5sp"
                    android:textStyle="bold" />
            </LinearLayout>
        </LinearLayout>

        <LinearLayout
            android:id="@+id/n_col_c"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center_horizontal"
            android:orientation="vertical">

            <ImageView
                android:id="@+id/n_ring_c"
                android:layout_width="56dp"
                android:layout_height="56dp"
                android:contentDescription="Charging case" />

            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:gravity="center_vertical"
                android:orientation="horizontal">

                <ImageView
                    android:id="@+id/n_batt_c"
                    android:layout_width="11dp"
                    android:layout_height="15dp"
                    android:contentDescription="@null" />

                <TextView
                    android:id="@+id/n_pct_c"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="4dp"
                    android:textAppearance="@android:style/TextAppearance.Material.Notification.Title"
                    android:textSize="13.5sp"
                    android:textStyle="bold" />
            </LinearLayout>
        </LinearLayout>

        <LinearLayout
            android:id="@+id/n_col_r"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="center_horizontal"
            android:orientation="vertical">

            <ImageView
                android:id="@+id/n_ring_r"
                android:layout_width="56dp"
                android:layout_height="56dp"
                android:contentDescription="Right earbud" />

            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:gravity="center_vertical"
                android:orientation="horizontal">

                <ImageView
                    android:id="@+id/n_batt_r"
                    android:layout_width="11dp"
                    android:layout_height="15dp"
                    android:contentDescription="@null" />

                <TextView
                    android:id="@+id/n_pct_r"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="4dp"
                    android:textAppearance="@android:style/TextAppearance.Material.Notification.Title"
                    android:textSize="13.5sp"
                    android:textStyle="bold" />
            </LinearLayout>
        </LinearLayout>
    </LinearLayout>
</LinearLayout>
""",
    )
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/BudsNotificationRenderer.kt",
        """package com.spizganed.quickbuds.ui

import android.content.Context
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF

object BudsNotificationRenderer {

    private fun isNight(context: Context): Boolean {
        val mask = context.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK
        return mask != Configuration.UI_MODE_NIGHT_NO
    }

    /** Crisp frosted circular badge (#D6D8DC) housing the anti-aliased Air7 earbud or case render. */
    fun badgeBitmap(context: Context, drawableRes: Int, isCase: Boolean): Bitmap {
        val size = 168
        val out = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(out)
        val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.rgb(214, 216, 220)
            style = Paint.Style.FILL
        }
        val r = size / 2f
        canvas.drawCircle(r, r, r, bgPaint)

        val raw = BitmapFactory.decodeResource(context.resources, drawableRes)
        if (raw != null) {
            val targetSpan = if (isCase) size * 0.74f else size * 0.70f
            val scale = minOf(targetSpan / raw.width.toFloat(), targetSpan / raw.height.toFloat())
            val w = (raw.width * scale).toInt().coerceAtLeast(1)
            val h = (raw.height * scale).toInt().coerceAtLeast(1)
            val scaled = Bitmap.createScaledBitmap(raw, w, h, true)
            val imgPaint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
            val left = (size - w) / 2f
            val top = (size - h) / 2f
            canvas.drawBitmap(scaled, left, top, imgPaint)
            if (scaled !== raw) scaled.recycle()
            raw.recycle()
        }
        return out
    }

    /** Crisp filled vertical battery glyph beside each percentage label. */
    fun batteryBitmap(context: Context, pct: Int, darkSurface: Boolean? = null): Bitmap {
        val w = 36
        val h = 48
        val out = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(out)
        val darkBg = darkSurface ?: isNight(context)
        val trackColor = if (darkBg) Color.argb(85, 255, 255, 255) else Color.argb(65, 32, 33, 36)
        val fillColor = when {
            pct < 0 -> trackColor
            pct <= 20 -> Color.rgb(234, 67, 53)
            darkBg -> Color.rgb(242, 243, 245)
            else -> Color.rgb(32, 33, 36)
        }

        val trackPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = trackColor
            style = Paint.Style.FILL
        }
        val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = fillColor
            style = Paint.Style.FILL
        }

        val capRect = RectF(12f, 2f, 24f, 6.5f)
        canvas.drawRoundRect(capRect, 2f, 2f, if (pct >= 96) fillPaint else trackPaint)

        val bodyRect = RectF(6f, 6.5f, 30f, 45f)
        canvas.drawRoundRect(bodyRect, 5f, 5f, trackPaint)

        if (pct > 0) {
            val clamped = pct.coerceIn(0, 100) / 100f
            val bodyH = bodyRect.height()
            val fillTop = bodyRect.bottom - bodyH * clamped
            canvas.save()
            val path = android.graphics.Path().apply {
                addRoundRect(bodyRect, 5f, 5f, android.graphics.Path.Direction.CW)
            }
            canvas.clipPath(path)
            canvas.drawRect(bodyRect.left, fillTop, bodyRect.right, bodyRect.bottom, fillPaint)
            canvas.restore()
        }
        return out
    }
}
""",
    )


def _write_connect_popup_kt(root: Path) -> None:
    """Floating bottom connection card matching Pure OLED Black & active Green/Titanium Air7 renders."""
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/ConnectPopup.kt",
        """package com.spizganed.quickbuds.ui

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.TextUtils
import android.view.Gravity
import android.view.MotionEvent
import android.view.ViewTreeObserver
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.spizganed.quickbuds.R

class ConnectPopup(private val context: Context) {

    private val windowManager = context.getSystemService(WindowManager::class.java)
    private val handler = Handler(Looper.getMainLooper())
    private val autoDismiss = Runnable { dismiss() }

    private var rootView: FrameLayout? = null
    private var cardView: LinearLayout? = null
    private var titleView: TextView? = null
    private var slotViews: List<BatterySlot>? = null
    private var dismissing = false

    val isShowing: Boolean
        get() = rootView != null && !dismissing

    private class BatterySlot(
        val column: LinearLayout,
        val badge: ImageView,
        val battIcon: ImageView,
        val pct: TextView,
        val isCase: Boolean,
        val label: String
    )

    @SuppressLint("ClickableViewAccessibility")
    fun show(deviceName: String, left: Int?, case: Int?, right: Int?) {
        if (!Settings.canDrawOverlays(context)) return
        if (rootView != null && !dismissing) {
            titleView?.text = deviceName
            updateBattery(left, case, right)
            scheduleAutoDismiss()
            return
        }
        if (dismissing) removeImmediately()

        val dp = { v: Float -> ThemeRes.dp(context, v) }
        val root = FrameLayout(context).apply {
            clipChildren = false
            clipToPadding = false
            setOnTouchListener { _, event ->
                if (event.action == MotionEvent.ACTION_OUTSIDE || event.action == MotionEvent.ACTION_DOWN) {
                    dismiss()
                    true
                } else {
                    false
                }
            }
        }

        val cardBg = GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            cornerRadius = dp(26f).toFloat()
            setColor(Color.rgb(22, 22, 24))
            setStroke(dp(1f).coerceAtLeast(1), Color.rgb(35, 35, 39))
        }

        val card = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            background = cardBg
            elevation = dp(10f).toFloat()
            clipToOutline = true
            setPadding(dp(20f), dp(20f), dp(20f), dp(18f))
            isClickable = true
            isFocusable = true
            setOnClickListener {
                Haptics.commit(it)
                openMain()
                dismiss()
            }
        }

        val mac = Air7ColorStore.activeMac(context)
        val header = TextView(context).apply {
            text = deviceName
            textSize = 16.5f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
            maxLines = 1
            ellipsize = TextUtils.TruncateAt.END
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
        }
        titleView = header

        val batteryRow = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_HORIZONTAL
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
        }

        val specs = listOf(
            Triple(Air7ColorStore.leftDrawable(context, mac), R.string.status_left, left to false),
            Triple(Air7ColorStore.caseOpenDrawable(context, mac), R.string.status_case, case to true),
            Triple(Air7ColorStore.rightDrawable(context, mac), R.string.status_right, right to false)
        )
        val slots = specs.map { (resId, labelRes, levelAndCase) ->
            val slot = buildSlot(resId, context.getString(labelRes), levelAndCase.first, levelAndCase.second)
            batteryRow.addView(slot.column, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            slot
        }
        slotViews = slots
        card.addView(batteryRow)
        card.addView(header, (header.layoutParams as LinearLayout.LayoutParams).apply { topMargin = dp(14f) })

        val maxCardWidth = dp(420f)
        val width = minOf(context.resources.displayMetrics.widthPixels - dp(28f), maxCardWidth)
            .coerceAtLeast(LinearLayout.LayoutParams.WRAP_CONTENT)
        val cardLp = FrameLayout.LayoutParams(width, FrameLayout.LayoutParams.WRAP_CONTENT).apply {
            gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
            leftMargin = dp(14f)
            rightMargin = dp(14f)
            topMargin = dp(12f)
            bottomMargin = dp(24f)
        }
        root.addView(card, cardLp)

        val wmParams = WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.BOTTOM
        }

        val animScale = animatorScale()
        if (animScale != 0f) card.alpha = 0f

        try {
            windowManager?.addView(root, wmParams)
        } catch (_: Exception) {
            return
        }

        rootView = root
        cardView = card
        dismissing = false

        if (animScale != 0f) {
            card.viewTreeObserver.addOnPreDrawListener(object : ViewTreeObserver.OnPreDrawListener {
                override fun onPreDraw(): Boolean {
                    card.viewTreeObserver.removeOnPreDrawListener(this)
                    if (rootView !== root || dismissing) return true
                    card.translationY = (card.height + dp(24f)).toFloat()
                    card.animate()
                        .alpha(1f)
                        .translationY(0f)
                        .setDuration(Motion.OPEN_MS)
                        .setInterpolator(Motion.ENTER)
                        .start()
                    return true
                }
            })
        }

        scheduleAutoDismiss()
    }

    fun updateBattery(left: Int?, case: Int?, right: Int?) {
        val slots = slotViews ?: return
        val levels = listOf(left, case, right)
        slots.forEachIndexed { i, slot -> bindSlot(slot, levels[i]) }
    }

    fun dismiss() {
        handler.removeCallbacks(autoDismiss)
        val root = rootView ?: return
        val card = cardView ?: return
        if (dismissing) return
        dismissing = true

        if (animatorScale() == 0f) {
            removeImmediately()
            return
        }
        val dp24 = ThemeRes.dp(context, 24f).toFloat()
        card.animate().cancel()
        card.animate()
            .alpha(0f)
            .translationY(card.height + dp24)
            .setDuration(Motion.CLOSE_MS)
            .setInterpolator(Motion.EXIT)
            .withEndAction {
                if (rootView === root) removeImmediately()
            }
            .start()
    }

    private fun buildSlot(
        resId: Int,
        labelText: String,
        level: Int?,
        isCase: Boolean
    ): BatterySlot {
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        val column = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        val badge = ImageView(context).apply {
            layoutParams = LinearLayout.LayoutParams(dp(64f), dp(64f))
            setImageBitmap(BudsNotificationRenderer.badgeBitmap(context, resId, isCase))
            contentDescription = labelText
        }
        val battIcon = ImageView(context).apply {
            layoutParams = LinearLayout.LayoutParams(dp(12f), dp(16f)).apply { marginEnd = dp(4f) }
            contentDescription = null
        }
        val pct = TextView(context).apply {
            textSize = 15.5f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            gravity = Gravity.CENTER
        }
        val pctRow = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(8f) }
            addView(battIcon)
            addView(pct)
        }
        val label = TextView(context).apply {
            text = labelText
            textSize = 12f
            setTextColor(Color.rgb(142, 142, 147))
            gravity = Gravity.CENTER
            maxLines = 1
            ellipsize = TextUtils.TruncateAt.END
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(2f) }
        }
        column.addView(badge)
        column.addView(pctRow)
        column.addView(label)
        return BatterySlot(column, badge, battIcon, pct, isCase, labelText).also { bindSlot(it, level) }
    }

    private fun bindSlot(slot: BatterySlot, rawLevel: Int?) {
        val valid = rawLevel?.takeIf { it in 0..100 }
        val pctStr = if (valid != null) "$valid%" else "—"
        slot.pct.text = pctStr
        slot.pct.setTextColor(if (valid != null) Color.WHITE else Color.rgb(142, 142, 147))
        slot.battIcon.setImageBitmap(BudsNotificationRenderer.batteryBitmap(context, valid ?: -1, darkSurface = true))
        slot.column.contentDescription = "${slot.label} $pctStr"
    }

    private fun openMain() {
        runCatching {
            val intent = Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
        }
    }

    private fun scheduleAutoDismiss() {
        handler.removeCallbacks(autoDismiss)
        handler.postDelayed(autoDismiss, 6_000L)
    }

    private fun removeImmediately() {
        val root = rootView ?: return
        runCatching { windowManager?.removeViewImmediate(root) }
        rootView = null
        cardView = null
        titleView = null
        slotViews = null
        dismissing = false
    }

    private fun animatorScale(): Float = runCatching {
        Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f)
    }.getOrDefault(1f)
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
            android:layout_height="50dp"
            android:orientation="horizontal"
            android:gravity="center_vertical"
            android:paddingStart="16dp"
            android:paddingEnd="8dp"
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

            <!-- Compatibility hidden button -->
            <ImageButton
                android:id="@+id/btnModel"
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
                android:paddingStart="14dp"
                android:paddingEnd="14dp"
                android:paddingBottom="24dp">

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
                        android:layout_marginTop="0dp">

                        <LinearLayout
                            android:id="@+id/batteryCard"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:layout_marginTop="62dp"
                            android:background="@drawable/air7_oled_card"
                            android:orientation="vertical"
                            android:gravity="center_horizontal"
                            android:paddingStart="20dp"
                            android:paddingEnd="20dp"
                            android:paddingTop="60dp"
                            android:paddingBottom="18dp">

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
                            android:id="@+id/air7HeroPairImage"
                            android:layout_width="206dp"
                            android:layout_height="122dp"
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

                    <!-- Real Audio Enhancements Card (Spatial Audio & Volume Enhancer — Air7 064812 has no Golden Sound) -->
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
                                android:id="@+id/air7LeftBudImage"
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
                                android:id="@+id/air7RightBudImage"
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
                            android:id="@+id/air7CaseOpenImage"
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

                    <!-- Connected Device Card with real Hi-Res closed case & Colour Finish Selector -->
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
                                android:id="@+id/air7CaseClosedImage"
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
                            <TextView android:id="@+id/air7ModelNameValue" android:layout_width="wrap_content" android:layout_height="wrap_content" android:maxWidth="190dp" android:ellipsize="end" android:singleLine="true" android:text="realme Buds Air7" android:textColor="#FFFFFF" android:textSize="13sp" android:fontFamily="sans-serif-medium" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:layout_marginStart="20dp" android:layout_marginEnd="20dp" android:background="#202024" />

                        <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:gravity="center_vertical" android:paddingStart="20dp" android:paddingEnd="20dp">
                            <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="Model ID" android:textColor="#8E8E93" android:textSize="13sp" android:fontFamily="sans-serif" />
                            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="064812 · RMX3892" android:textColor="#E5E5EA" android:textSize="12.5sp" android:fontFamily="monospace" />
                        </LinearLayout>

                        <View android:layout_width="match_parent" android:layout_height="1dp" android:layout_marginStart="20dp" android:layout_marginEnd="20dp" android:background="#202024" />

                        <!-- Per-pair Earbud Colour Finish Row (Pine Green vs Titanium Grey) -->
                        <LinearLayout
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:gravity="center_vertical"
                            android:paddingStart="20dp"
                            android:paddingEnd="18dp"
                            android:paddingTop="11dp"
                            android:paddingBottom="11dp">
                            <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Earbud finish" android:textColor="#FFFFFF" android:textSize="13.5sp" android:fontFamily="sans-serif-medium" />
                                <TextView android:id="@+id/air7ColorSubtitle" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Pine Green" android:textColor="#8E8E93" android:textSize="11sp" android:fontFamily="sans-serif" />
                            </LinearLayout>
                            <View
                                android:id="@+id/air7SwatchGreen"
                                android:layout_width="28dp"
                                android:layout_height="28dp"
                                android:layout_marginEnd="10dp"
                                android:clickable="true"
                                android:focusable="true"
                                android:contentDescription="Pine Green finish" />
                            <View
                                android:id="@+id/air7SwatchTitan"
                                android:layout_width="28dp"
                                android:layout_height="28dp"
                                android:clickable="true"
                                android:focusable="true"
                                android:contentDescription="Titanium Grey finish" />
                        </LinearLayout>

                        <LinearLayout
                            android:id="@+id/air7PairSwitchRow"
                            android:layout_width="match_parent"
                            android:layout_height="wrap_content"
                            android:visibility="gone"
                            android:orientation="vertical">
                            <View android:layout_width="match_parent" android:layout_height="1dp" android:layout_marginStart="20dp" android:layout_marginEnd="20dp" android:background="#202024" />
                            <LinearLayout
                                android:layout_width="match_parent"
                                android:layout_height="46dp"
                                android:gravity="center_vertical"
                                android:paddingStart="20dp"
                                android:paddingEnd="18dp">
                                <TextView
                                    android:id="@+id/air7PairSwitchLabel"
                                    android:layout_width="0dp"
                                    android:layout_height="wrap_content"
                                    android:layout_weight="1"
                                    android:ellipsize="end"
                                    android:singleLine="true"
                                    android:text="Active pair"
                                    android:textColor="#8E8E93"
                                    android:textSize="12sp"
                                    android:fontFamily="sans-serif" />
                                <TextView
                                    android:id="@+id/air7PairSwitchBtn"
                                    android:layout_width="wrap_content"
                                    android:layout_height="28dp"
                                    android:background="@drawable/air7_pill_outline"
                                    android:gravity="center"
                                    android:paddingStart="12dp"
                                    android:paddingEnd="12dp"
                                    android:text="Switch pair"
                                    android:textColor="#FFFFFF"
                                    android:textSize="11sp"
                                    android:fontFamily="sans-serif-medium"
                                    android:clickable="true"
                                    android:focusable="true" />
                            </LinearLayout>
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
                                <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Alerts, connection, updates &amp; privacy" android:textColor="#8E8E93" android:textSize="11.5sp" android:fontFamily="sans-serif" />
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

        <!-- Fixed Android Bottom Navigation Bar (Sound | System | Status — flush edge-to-edge!) -->
        <LinearLayout
            android:id="@+id/air7BottomNav"
            android:layout_width="match_parent"
            android:layout_height="60dp"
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
    _replace_once(
        root,
        pal_rel,
        "    fun active(c: Context): Palette {\n        val id = activeId(c)\n        if (id in builtInIds()) return builtIn(c, id)\n        return custom(c).firstOrNull { it.id == id } ?: builtIn(c, OLED)\n    }",
        "    fun active(c: Context): Palette = builtIn(c, OLED)",
    )
    _replace_once(
        root,
        pal_rel,
        "    fun auto(c: Context) = prefs(c).getBoolean(KEY_AUTO, false)",
        "    fun auto(c: Context) = false",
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

    # 5. Unify SettingRowFactory switches (SamsungSwitch canvas pill everywhere), dividers, back headerBar & headings
    srf_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/SettingRowFactory.kt"
    srf_p = root / srf_rel
    srf_s = srf_p.read_text(encoding="utf-8")
    sm_start = srf_s.index("    private fun styleMaterial(context: Context, sw: Switch) = sw.apply {")
    sm_end = srf_s.index("\n    /** A switch row bound to a boolean in the app prefs.", sm_start)
    srf_s = (
        srf_s[:sm_start]
        + "    private fun styleMaterial(context: Context, sw: Switch) = sw.apply {\n        applySamsungStyle()\n    }\n"
        + srf_s[sm_end:]
    )
    srf_p.write_text(srf_s, encoding="utf-8")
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
            // Pure OLED hairline divider inside cards (matching main screen cards).
            layoutParams = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, ThemeRes.dp(context, 1f).coerceAtLeast(1))
                .apply { marginStart = ThemeRes.dp(context, 16f); marginEnd = marginStart }
            setBackgroundColor(0xFF232327.toInt())
            return@apply
        }""",
    )
    _replace_once(
        root,
        srf_rel,
        """    fun title(context: Context, textRes: Int): TextView = WholeWords(context).apply {
        setText(textRes)
        setTextColor(ThemeRes.color(context, R.attr.appColorTextPrimary))
        setTextSize(TypedValue.COMPLEX_UNIT_SP, if (ThemeRes.glass(context)) 32f else if (ThemeRes.material(context)) 30f else 26f)
        typeface = ThemeRes.headline(context)
        setPadding(ThemeRes.dp(context, 4f), 0, 0, ThemeRes.dp(context, 12f))
    }""",
        """    fun title(context: Context, textRes: Int): TextView = WholeWords(context).apply {
        setText(textRes)
        setTextColor(ThemeRes.color(context, R.attr.appColorTextPrimary))
        setTextSize(TypedValue.COMPLEX_UNIT_SP, 24f)
        typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
        setPadding(ThemeRes.dp(context, 4f), 0, 0, ThemeRes.dp(context, 12f))
    }

    /** Sub-screen top bar with crisp white back chevron and 20sp OLED title. */
    fun headerBar(context: Context, textRes: Int, onTitle: ((TextView) -> Unit)? = null): LinearLayout {
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        val headingView = title(context, textRes).apply {
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 20f)
            setPadding(0, 0, 0, 0)
            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
        }
        onTitle?.invoke(headingView)
        val back = android.widget.ImageButton(context).apply {
            layoutParams = LinearLayout.LayoutParams(dp(40f), dp(40f)).apply {
                marginEnd = dp(6f)
            }
            setBackgroundResource(R.drawable.air7_ripple_circle)
            setImageResource(R.drawable.ic_air7_back)
            scaleType = ImageView.ScaleType.CENTER_INSIDE
            setPadding(dp(8f), dp(8f), dp(8f), dp(8f))
            contentDescription = "Back"
            setOnClickListener { (context as? android.app.Activity)?.finish() }
        }
        return LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, 0, 0, dp(12f))
            addView(back)
            addView(headingView)
        }
    }""",
    )
    _replace_once(
        root,
        srf_rel,
        """    fun sectionLabel(context: Context, textRes: Int): TextView = TextView(context).apply {
        setText(textRes)
        val material = ThemeRes.material(context)
        setTextColor(ThemeRes.color(context, if (material) R.attr.appColorAccent else R.attr.appColorTextSecondary))
        if (material) typeface = ThemeRes.medium(context)
        textSize = 14f
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        setPadding(dp(4f), dp(16f), 0, dp(8f))
    }""",
        """    fun sectionLabel(context: Context, textRes: Int): TextView = TextView(context).apply {
        setText(textRes)
        setTextColor(0xFF8E8E93.toInt())
        typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
        textSize = 13.5f
        val dp = { v: Float -> ThemeRes.dp(context, v) }
        setPadding(dp(4f), dp(16f), 0, dp(8f))
    }""",
    )
    _replace_once(
        root,
        srf_rel,
        """    fun screen(context: Context): LinearLayout = LinearLayout(context).apply {
        orientation = LinearLayout.VERTICAL
        setBackgroundColor(ThemeRes.color(context, R.attr.appColorBg))
        ThemeRes.screenPadding(this)
    }""",
        """    fun screen(context: Context): LinearLayout = LinearLayout(context).apply {
        orientation = LinearLayout.VERTICAL
        setBackgroundColor(ThemeRes.color(context, R.attr.appColorBg))
        ThemeRes.screenPadding(this, sideDp = 14f, vertDp = 10f)
    }""",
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


def _patch_settings_and_subscreens(root: Path) -> None:
    """Replace SettingsActivity with clean AirBuds 7 OLED settings (zero ThemeActivity/Wallpaper/Glass) and add back headers."""
    settings_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/SettingsActivity.kt"
    _replace_once(
        root,
        settings_rel,
        """    override fun onCreate(savedInstanceState: Bundle?) {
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
    }""",
        """    override fun onCreate(savedInstanceState: Bundle?) {
        ThemeRes.select(this)
        super.onCreate(savedInstanceState)

        val root = SettingRowFactory.screen(this)
        root.addView(SettingRowFactory.headerBar(this, R.string.settings_title))

        fun section(labelRes: Int, vararg rows: android.view.View) {
            root.addView(SettingRowFactory.sectionLabel(this, labelRes))
            val card = SettingRowFactory.card(this)
            rows.forEach { SettingRowFactory.addRow(card, it) }
            root.addView(card)
        }

        fun link(icon: Int, title: Int, sub: Int, onClick: () -> Unit) =
            SettingRowFactory.build(this, icon, title, sub, SettingRowFactory.buildChevron(this), onClick = onClick)

        fun toggle(icon: Int, title: Int, sub: Int, key: String, default: Boolean) =
            SettingRowFactory.prefSwitch(this, icon, title, sub, key, default)

        val prefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        val ancConnectRow = link(R.drawable.ic_connect_mode, R.string.settings_anc_connect_title, 0) {
            showAncOnConnectSheet()
        }
        ancConnectSubtitle = SettingRowFactory.subtitle(this, ancConnectRow)

        val connectPopupSw = SettingRowFactory.buildSwitch(
            this,
            prefs.getBoolean(KEY_CONNECT_POPUP, false) && canPopup()
        )
        val connectPopupRow = SettingRowFactory.build(
            this, R.drawable.ic_popup, R.string.settings_connect_popup_title,
            0, connectPopupSw
        ) { connectPopupSw.performClick() }
        connectPopupSubtitle = SettingRowFactory.subtitle(this, connectPopupRow)
        connectPopupSw.setOnCheckedChangeListener { _, on ->
            if (revertingConnectPopup) return@setOnCheckedChangeListener
            if (!on) {
                prefs.edit().putBoolean(KEY_CONNECT_POPUP, false).apply()
                paintConnectPopupSubtitle()
                return@setOnCheckedChangeListener
            }
            if (Settings.canDrawOverlays(this)) {
                prefs.edit().putBoolean(KEY_CONNECT_POPUP, true).apply()
                paintConnectPopupSubtitle()
                return@setOnCheckedChangeListener
            }
            if (!notificationsAllowed() && android.os.Build.VERSION.SDK_INT >= 33) {
                pendingConnectPopup = true
                requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 1042)
                return@setOnCheckedChangeListener
            }
            prefs.edit().putBoolean(KEY_CONNECT_POPUP, true).apply()
            paintConnectPopupSubtitle()
            val overlayIntent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName"))
            val overlaySupported = packageManager.resolveActivity(overlayIntent, 0) != null
            val sheet = BottomSheetDialog(this)
            if (overlaySupported) {
                sheet.title("Connection popup enabled")
                    .message("A floating heads-up banner will pop down whenever your Air7 connects. You can also turn on Display over other apps for the bottom card if your phone supports it.")
                    .confirm("Use banner popup") { sheet.close() }
                    .cancel("Overlay settings") {
                        sheet.close()
                        runCatching { startActivity(overlayIntent) }
                    }
                    .show()
            } else {
                sheet.title("Using heads-up banner mode")
                    .message("This phone doesn't support Display over other apps, so AirBuds 7 will show a floating top heads-up card with your earbuds and battery when you connect.")
                    .confirm(getString(R.string.welcome_done)) { sheet.close() }
                    .show()
            }
        }
        connectPopupSwitch = connectPopupSw

        val languageRow = link(R.drawable.ic_language, R.string.settings_language_title, 0) {
            startActivity(Intent(this, LanguageActivity::class.java))
        }
        languageSubtitle = SettingRowFactory.subtitle(this, languageRow)

        val version = UpdateChecker.installed(this)
        val updateRow = link(R.drawable.ic_update, R.string.row_update_title, 0) {
            startActivity(Intent(this, UpdateActivity::class.java))
        }
        SettingRowFactory.subtitle(this, updateRow).text =
            SettingRowFactory.described(getString(R.string.update_row_desc), getString(R.string.settings_update_sub, version))

        section(
            R.string.problem_cat_connection,
            backgroundRow(this).also { background = it },
            connectPopupRow
        )
        section(
            R.string.anc_section,
            ancConnectRow,
            toggle(R.drawable.ic_anc, R.string.settings_anc_pick_title, R.string.settings_anc_pick_sub, KEY_ANC_PICK_FIRST, false),
            link(R.drawable.ic_mode_transparency, R.string.settings_tile_title, R.string.settings_cycle_sub) {
                startActivity(Intent(this, NoiseCycleActivity::class.java))
            }
        )
        section(
            R.string.problem_cat_battery,
            link(R.drawable.ic_notifications, R.string.setup_perm_notif, R.string.settings_notif_sub) {
                startActivity(Intent(this, NotificationSettingsActivity::class.java))
            },
            link(R.drawable.ic_warning, R.string.lowbat_title, R.string.lowbat_main_sub) {
                startActivity(Intent(this, LowBatteryActivity::class.java))
            },
            toggle(R.drawable.ic_battery, R.string.settings_clear_battery_title, R.string.settings_clear_battery_sub, BudsService.PREF_CLEAR_BATTERY, false)
        )
        section(
            R.string.settings_app,
            languageRow,
            toggle(R.drawable.ic_haptics, R.string.settings_haptics_title, R.string.settings_haptics_sub, KEY_HAPTICS, true),
            updateRow,
            link(R.drawable.ic_shield, R.string.about_privacy_title, R.string.settings_privacy_sub) {
                startActivity(Intent(this, PrivacyActivity::class.java))
            },
            link(R.drawable.ic_info, R.string.settings_about_title, R.string.settings_about_sub) {
                startActivity(Intent(this, AboutActivity::class.java))
            }
        )
        setContentView(SettingRowFactory.page(root))
    }""",
    )

    # Set SettingsActivity background service default OFF & remove confirmation friction + KEY_DEV_TOOLS_BUTTON
    _replace_once(
        root,
        settings_rel,
        """        fun backgroundRow(a: Activity): LinearLayout {
            val prefs = a.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE)
            val key = BudsService.PREF_BACKGROUND
            val sw = SettingRowFactory.buildSwitch(a, prefs.getBoolean(key, true))
            var reverting = false
            sw.setOnCheckedChangeListener { _, on ->
                if (reverting) return@setOnCheckedChangeListener
                if (on) {
                    // The service is still bound by the open main screen, so nothing needs restarting.
                    prefs.edit().putBoolean(key, true).apply()
                    // A widget tap opens the app while the service is off, so the widgets take the new tap action.
                    com.spizganed.quickbuds.widget.QuickBudsWidget.refreshAll(a)
                    return@setOnCheckedChangeListener
                }
                reverting = true
                sw.isChecked = true
                reverting = false
                ConfirmDialog.show(
                    a, a.getString(R.string.settings_background_warn_title),
                    a.getString(R.string.settings_background_warn_body),
                    a.getString(R.string.settings_background_warn_action)
                ) {
                    prefs.edit().putBoolean(key, false).apply()
                    com.spizganed.quickbuds.widget.QuickBudsWidget.refreshAll(a)
                    reverting = true
                    sw.isChecked = false
                    reverting = false
                }
            }
            return SettingRowFactory.build(
                a, R.drawable.ic_power, R.string.settings_background_title, R.string.settings_background_sub, sw
            ) { sw.performClick() }.apply {
                tag = { reverting = true; sw.isChecked = prefs.getBoolean(key, true); reverting = false }
            }
        }""",
        """        fun backgroundRow(a: Activity): LinearLayout {
            val prefs = a.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE)
            val key = BudsService.PREF_BACKGROUND
            val sw = SettingRowFactory.buildSwitch(a, prefs.getBoolean(key, false))
            var reverting = false
            sw.setOnCheckedChangeListener { _, on ->
                if (reverting) return@setOnCheckedChangeListener
                prefs.edit().putBoolean(key, on).apply()
                com.spizganed.quickbuds.widget.QuickBudsWidget.refreshAll(a)
            }
            return SettingRowFactory.build(
                a, R.drawable.ic_power, R.string.settings_background_title, R.string.settings_background_sub, sw
            ) { sw.performClick() }.apply {
                tag = { reverting = true; sw.isChecked = prefs.getBoolean(key, false); reverting = false }
            }
        }""",
    )
    _replace_once(
        root,
        settings_rel,
        "        const val KEY_DEV_TOOLS_BUTTON = \"devToolsButton\"\n",
        "",
    )
    _replace_once(
        root,
        settings_rel,
        "    private var connectPopupSwitch: Switch? = null",
        "    private var connectPopupSwitch: Switch? = null\n    private var connectPopupSubtitle: android.widget.TextView? = null",
    )
    _replace_once(
        root,
        settings_rel,
        """        if (connectPopupSwitch?.isChecked != connectOn) {
            revertingConnectPopup = true
            connectPopupSwitch?.isChecked = connectOn
            revertingConnectPopup = false
        }
    }

    /** The connect popup needs to draw over other apps. Without that, Android 16 shows it as a live update. */
    private fun canPopup() = Settings.canDrawOverlays(this) || BudsService.liveUpdates(this)""",
        """        if (connectPopupSwitch?.isChecked != connectOn) {
            revertingConnectPopup = true
            connectPopupSwitch?.isChecked = connectOn
            revertingConnectPopup = false
        }
        paintConnectPopupSubtitle()
    }

    private fun notificationsAllowed(): Boolean =
        getSystemService(android.app.NotificationManager::class.java)?.areNotificationsEnabled() != false

    private fun paintConnectPopupSubtitle() {
        val prefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        val enabled = prefs.getBoolean(KEY_CONNECT_POPUP, false) && canPopup()
        connectPopupSubtitle?.text = when {
            enabled && Settings.canDrawOverlays(this) -> "Floating bottom card over apps"
            enabled -> "Heads-up banner mode (no overlay needed)"
            else -> "Pop-up card or heads-up banner when buds connect"
        }
    }

    private fun canPopup() = Settings.canDrawOverlays(this) || notificationsAllowed() || BudsService.liveUpdates(this)""",
    )

    # Clean AboutActivity: zero QuickBuds links, zero Discord, zero Ko-fi, zero License card, zero Dev Tools switch
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/AboutActivity.kt",
        """package com.spizganed.quickbuds.ui

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.spizganed.quickbuds.R

class AboutActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        ThemeRes.select(this)
        super.onCreate(savedInstanceState)
        val p = ThemeRes.palette(this)
        val dp = { v: Float -> ThemeRes.dp(this, v) }
        val root = SettingRowFactory.screen(this)
        root.addView(SettingRowFactory.headerBar(this, R.string.settings_about_title))

        val pairIcon = ImageView(this).apply {
            setImageResource(Air7ColorStore.pairDrawable(this@AboutActivity))
            scaleType = ImageView.ScaleType.FIT_CENTER
            layoutParams = LinearLayout.LayoutParams(dp(120f), dp(80f)).apply {
                gravity = Gravity.CENTER_HORIZONTAL
                topMargin = dp(20f)
            }
        }
        root.addView(pairIcon)

        root.addView(TextView(this).apply {
            setText(R.string.app_name)
            textSize = 26f
            typeface = ThemeRes.headline(context)
            setTextColor(p.text)
            gravity = Gravity.CENTER
            setPadding(0, dp(10f), 0, 0)
        })
        root.addView(TextView(this).apply {
            text = getString(R.string.about_version, UpdateChecker.installed(this@AboutActivity))
            textSize = 14f
            setTextColor(p.textSecondary)
            gravity = Gravity.CENTER
            setPadding(0, dp(4f), 0, dp(16f))
        })
        root.addView(TextView(this).apply {
            setText(R.string.about_tagline)
            textSize = 15f
            setTextColor(p.text)
            gravity = Gravity.CENTER
            setPadding(dp(12f), 0, dp(12f), 0)
        })

        val githubRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            background = ThemeRes.ripple(this@AboutActivity, ThemeRes.card(this@AboutActivity, 18f))
            layoutParams = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, dp(52f)).apply {
                topMargin = dp(24f)
            }
            contentDescription = getString(R.string.about_github_desc)
            addView(ImageView(this@AboutActivity).apply {
                setImageDrawable(ThemeRes.tint(this@AboutActivity, R.drawable.ic_github, p.accent))
                layoutParams = LinearLayout.LayoutParams(dp(22f), dp(22f)).apply { marginEnd = dp(10f) }
            })
            addView(TextView(this@AboutActivity).apply {
                setText(R.string.about_github)
                textSize = 15f
                typeface = ThemeRes.medium(context)
                setTextColor(p.text)
            })
            setOnClickListener { runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(GITHUB_URL))) } }
        }
        root.addView(githubRow)

        setContentView(SettingRowFactory.page(root))
    }

    companion object {
        const val GITHUB_URL = "https://github.com/liveshine/Buds"
    }
}
""",
    )

    # Clean PrivacyActivity: local-only Bluetooth privacy & optional GitHub update check (no telemetry/beta/install ID)
    _write(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/PrivacyActivity.kt",
        """package com.spizganed.quickbuds.ui

import android.app.Activity
import android.os.Bundle
import android.widget.LinearLayout
import android.widget.TextView
import com.spizganed.quickbuds.R

class PrivacyActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        ThemeRes.select(this)
        super.onCreate(savedInstanceState)
        val p = ThemeRes.palette(this)
        val dp = { v: Float -> ThemeRes.dp(this, v) }
        val root = SettingRowFactory.screen(this)
        root.addView(SettingRowFactory.headerBar(this, R.string.about_privacy_title))

        root.addView(SettingRowFactory.card(this).apply {
            setPadding(dp(16f), dp(14f), dp(16f), dp(14f))
            (layoutParams as? LinearLayout.LayoutParams)?.topMargin = dp(12f)
            addView(TextView(this@PrivacyActivity).apply {
                text = getString(R.string.about_privacy_body)
                textSize = 14f
                setTextColor(p.textSecondary)
                setLineSpacing(0f, 1.2f)
            })
        })

        val prefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        val autoSwitch = SettingRowFactory.buildSwitch(this, prefs.getBoolean(UpdateChecker.KEY_AUTO, true))
        autoSwitch.setOnCheckedChangeListener { _, on ->
            prefs.edit().putBoolean(UpdateChecker.KEY_AUTO, on).apply()
            UpdateChecker.syncBackground(this)
        }
        root.addView(SettingRowFactory.card(this).apply {
            (layoutParams as? LinearLayout.LayoutParams)?.topMargin = dp(12f)
            SettingRowFactory.addRow(
                this,
                SettingRowFactory.build(
                    this@PrivacyActivity,
                    R.drawable.ic_update,
                    R.string.update_auto_title,
                    R.string.update_auto_sub,
                    autoSwitch
                ) { autoSwitch.performClick() }
            )
        })

        setContentView(SettingRowFactory.page(root))
    }
}
""",
    )

    # Remove betaSwitch row in UpdateActivity cleanly
    _replace_once(
        root,
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/UpdateActivity.kt",
        """            SettingRowFactory.addRow(this, SettingRowFactory.build(this@UpdateActivity, R.drawable.ic_update, R.string.update_auto_title, R.string.update_auto_sub, autoSwitch) { autoSwitch.performClick() })
            val betaSwitch = SettingRowFactory.buildSwitch(this@UpdateActivity, UpdateChecker.beta(this@UpdateActivity))
            betaSwitch.setOnCheckedChangeListener { _, on ->
                UpdateChecker.setBeta(this@UpdateActivity, on)
                if (!busy && downloadedApk == null) check()
            }
            SettingRowFactory.addRow(this, SettingRowFactory.build(this@UpdateActivity, R.drawable.ic_beta, R.string.update_beta_title, R.string.update_beta_sub, betaSwitch) { betaSwitch.performClick() })""",
        """            SettingRowFactory.addRow(this, SettingRowFactory.build(this@UpdateActivity, R.drawable.ic_update, R.string.update_auto_title, R.string.update_auto_sub, autoSwitch) { autoSwitch.performClick() })""",
    )

    # Strip old Look/ThemeActivity & telemetry/beta switches from SetupActivity cleanly
    setup_rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/SetupActivity.kt"
    _replace_once(
        root,
        setup_rel,
        "    private val total = 7\n",
        "    private val total = 6\n",
    )
    _replace_once(
        root,
        setup_rel,
        """            WELCOME -> welcome()
            LOOK -> look()
            PERMISSIONS -> permissions()
            EARBUDS -> earbuds()
            BACKGROUND -> background()
            PRIVACY -> privacy()""",
        """            WELCOME -> welcome()
            PERMISSIONS -> permissions()
            EARBUDS -> earbuds()
            BACKGROUND -> background()
            PRIVACY -> privacy()""",
    )
    setup_s = (root / setup_rel).read_text(encoding="utf-8")
    l_start = setup_s.index("    /** Style, theme and wallpaper colours")
    l_end = setup_s.index("    private fun bluetoothPermissions()", l_start)
    setup_s = setup_s[:l_start] + setup_s[l_end:]
    p_start = setup_s.index("    private fun privacy() {")
    p_end = setup_s.index("    private fun finishSetup()", p_start)
    clean_privacy_fn = """    private fun privacy() {
        heading(R.string.about_privacy_title, R.string.about_privacy_body)
        val autoSwitch = SettingRowFactory.buildSwitch(this, prefs.getBoolean(UpdateChecker.KEY_AUTO, true))
        autoSwitch.setOnCheckedChangeListener { _, on ->
            prefs.edit().putBoolean(UpdateChecker.KEY_AUTO, on).apply()
            UpdateChecker.syncBackground(this)
        }
        body.addView(SettingRowFactory.card(this).apply {
            SettingRowFactory.addRow(this, SettingRowFactory.build(
                this@SetupActivity, R.drawable.ic_update, R.string.update_auto_title, R.string.update_auto_sub, autoSwitch
            ) { autoSwitch.performClick() })
        })
    }

"""
    setup_s = setup_s[:p_start] + clean_privacy_fn + setup_s[p_end:]
    setup_s = setup_s.replace(
        """        private const val WELCOME = 0
        private const val PERMISSIONS = 1
        private const val EARBUDS = 2
        private const val BACKGROUND = 3
        private const val LOOK = 4
        private const val PRIVACY = 5""",
        """        private const val WELCOME = 0
        private const val PERMISSIONS = 1
        private const val EARBUDS = 2
        private const val BACKGROUND = 3
        private const val PRIVACY = 4""",
    )
    (root / setup_rel).write_text(setup_s, encoding="utf-8")

    # Consistent crisp OLED back bar on every reachable AirBuds 7 sub-screen
    sub_headers = [
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/EqActivity.kt",
         "        root.addView(SettingRowFactory.title(this, R.string.eq_title))",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.eq_title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/GestureActivity.kt",
         "        root.addView(SettingRowFactory.title(this, R.string.gesture_title))",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.gesture_title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/DualDeviceActivity.kt",
         "        root.addView(SettingRowFactory.title(this, title))",
         "        root.addView(SettingRowFactory.headerBar(this, title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/UpdateActivity.kt",
         "        root.addView(SettingRowFactory.title(this, R.string.update_title))",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.update_title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/NotificationSettingsActivity.kt",
         "        root.addView(SettingRowFactory.title(this, R.string.setup_perm_notif))",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.setup_perm_notif))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/LowBatteryActivity.kt",
         "        root.addView(SettingRowFactory.title(this, R.string.lowbat_title))",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.lowbat_title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/widget/NoiseCycleActivity.kt",
         "        root.addView(SettingRowFactory.title(this, if (id != WidgetSettings.NO_ID) R.string.widget_cycle else R.string.settings_tile_title))",
         "        root.addView(SettingRowFactory.headerBar(this, if (id != WidgetSettings.NO_ID) R.string.widget_cycle else R.string.settings_tile_title))"),
        ("app/src/main/kotlin/com/spizganed/quickbuds/ui/LanguageActivity.kt",
         "        heading = SettingRowFactory.title(this, R.string.settings_language_title)\n        root.addView(heading)",
         "        root.addView(SettingRowFactory.headerBar(this, R.string.settings_language_title) { heading = it })"),
    ]
    for sub_rel, old, new in sub_headers:
        _replace_once(root, sub_rel, old, new)


def _patch_bluetooth_and_notifications(root: Path) -> None:
    """Wire per-MAC colour tracking, Fast-Pair-style battery notification, and auto-shutdown background sync."""
    # 1. BudsDevice: record MAC + Bluetooth alias whenever a device is remembered
    dev_rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsDevice.kt"
    _replace_once(
        root,
        dev_rel,
        """    fun remember(context: Context, device: BluetoothDevice) {
        prefs(context).edit().putString(KEY_ADDRESS, device.address).apply()
    }""",
        """    fun remember(context: Context, device: BluetoothDevice) {
        prefs(context).edit().putString(KEY_ADDRESS, device.address).apply()
        com.spizganed.quickbuds.ui.Air7ColorStore.onDeviceSeen(context, device)
    }""",
    )

    # 2. BudsConnectionManager: update Air7ColorStore on link up & remove SupportAsk counter
    mgr_rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsConnectionManager.kt"
    _replace_once(
        root,
        mgr_rel,
        """        val device = audioDevice ?: lastDevice
        eqMac = device?.address""",
        """        val device = audioDevice ?: lastDevice
        if (device != null) com.spizganed.quickbuds.ui.Air7ColorStore.onDeviceSeen(context, device)
        eqMac = device?.address""",
    )
    _replace_once(
        root,
        mgr_rel,
        "        if (isReady) com.spizganed.quickbuds.ui.SupportAsk.countConnection(context, System.currentTimeMillis() - connectedAt)\n",
        "",
    )

    # 3. AndroidManifest: remove DevTools/Report/ModelTest/Theme activities & listen for ACL_DISCONNECTED
    manifest_rel = "app/src/main/AndroidManifest.xml"
    manifest = (root / manifest_rel).read_text(encoding="utf-8")
    for dead_block in (
        """        <activity
            android:name=".ui.DevToolsActivity"
            android:exported="false"
            android:screenOrientation="portrait" />\n\n""",
        """        <activity
            android:name=".ui.ReportActivity"
            android:exported="false"
            android:windowSoftInputMode="adjustResize"
            android:screenOrientation="portrait" />\n\n""",
        """        <activity
            android:name=".ui.ModelTestActivity"
            android:exported="false"
            android:screenOrientation="portrait" />\n\n""",
        """        <activity
            android:name=".ui.ThemeActivity"
            android:exported="false"
            android:screenOrientation="portrait" />\n\n""",
    ):
        manifest = manifest.replace(dead_block, "")
    acl_disc = '                <action android:name="android.bluetooth.device.action.ACL_CONNECTED" />'
    if acl_disc not in manifest:
        raise RuntimeError("AndroidManifest.xml: missing ACL_CONNECTED filter")
    manifest = manifest.replace(
        acl_disc,
        acl_disc + '\n                <action android:name="android.bluetooth.device.action.ACL_DISCONNECTED" />',
        1,
    )
    (root / manifest_rel).write_text(manifest, encoding="utf-8")

    # 4. KeepAliveReceiver: record MAC+alias, trigger quick one-shot battery sync when background service is off,
    #    and cancel synced notification automatically on ACL_DISCONNECTED
    rec_rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/KeepAliveReceiver.kt"
    _write(
        root,
        rec_rel,
        """package com.spizganed.quickbuds.bluetooth

import android.app.NotificationManager
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothProfile
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log
import androidx.core.content.IntentCompat
import com.spizganed.quickbuds.widget.WidgetStateStore

class KeepAliveReceiver : BroadcastReceiver() {

    private val ACL_FALLBACK_MS = 8_000L
    private val EXTRA_TRANSPORT = "android.bluetooth.device.extra.TRANSPORT"

    override fun onReceive(context: Context, intent: Intent) {
        val action = intent.action ?: return
        val device = IntentCompat.getParcelableExtra(intent, BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
            ?: return
        if (!BudsDevice.isBuds(context, device)) return

        val leTransport = intent.getIntExtra(EXTRA_TRANSPORT, BluetoothDevice.TRANSPORT_BREDR) == BluetoothDevice.TRANSPORT_LE
        if ((action == BluetoothDevice.ACTION_ACL_CONNECTED || action == BluetoothDevice.ACTION_ACL_DISCONNECTED) && leTransport) {
            return
        }

        if (action == BluetoothDevice.ACTION_ACL_DISCONNECTED) {
            context.getSystemService(NotificationManager::class.java)?.apply {
                cancel(BudsService.NOTIFICATION_SYNCED_ID)
                cancel(BudsService.NOTIFICATION_POPUP_ID)
            }
            if (BudsDevice.savedAddress(context) == device.address && !BudsService.backgroundAllowed(context)) {
                val st = WidgetStateStore.read(context)
                if (st.connected) WidgetStateStore.update(context) { it.connected = false }
            }
            return
        }

        if (action == BluetoothDevice.ACTION_ACL_CONNECTED) {
            BudsService.setAncConnectPending(context, true)
        }

        val quickSync = !BudsService.backgroundAllowed(context)
        when (action) {
            BluetoothDevice.ACTION_ACL_CONNECTED -> {
                BudsDevice.remember(context, device)
                Log.d("BudsConn", "KeepAlive: ACL_CONNECTED (quickSync=$quickSync)")
                fireConnect(context, ACL_FALLBACK_MS, quickSync)
            }
            "android.bluetooth.a2dp.profile.action.CONNECTION_STATE_CHANGED",
            "android.bluetooth.headset.profile.action.CONNECTION_STATE_CHANGED" -> {
                val state = intent.getIntExtra(BluetoothProfile.EXTRA_STATE, -1)
                if (state == BluetoothProfile.STATE_CONNECTED) {
                    BudsDevice.remember(context, device)
                    Log.d("BudsConn", "KeepAlive: profile CONNECTED (quickSync=$quickSync)")
                    fireConnect(context, 0L, quickSync)
                }
            }
        }
    }

    private fun fireConnect(context: Context, delayMs: Long, quickSync: Boolean) {
        val serviceIntent = Intent(context, BudsService::class.java)
        serviceIntent.action = if (quickSync) BudsService.ACTION_QUICK_SYNC else BudsService.ACTION_FORCE_CONNECT
        serviceIntent.putExtra(BudsService.EXTRA_DELAY_MS, delayMs)
        serviceIntent.putExtra(BudsService.EXTRA_FROM_LINK, true)
        startNoThrow({ context.startForegroundService(serviceIntent) }) {
            PacketLogger.error("KeepAlive start", it)
        }
    }
}

internal fun startNoThrow(start: () -> Unit, refused: (IllegalStateException) -> Unit) {
    try {
        start()
    } catch (e: IllegalStateException) {
        refused(e)
    }
}
""",
    )

    # 5. BudsService: Fast-Pair notification renderer + auto-shutdown after syncing when backgroundAllowed is false
    svc_rel = "app/src/main/kotlin/com/spizganed/quickbuds/bluetooth/BudsService.kt"
    _replace_once(
        root,
        svc_rel,
        """            ACTION_FORCE_CONNECT -> {
                val withAudio = intent.getBooleanExtra(EXTRA_WITH_AUDIO, false)
                val user = intent.getBooleanExtra(EXTRA_USER_CONNECT, false)
                // KeepAliveReceiver: Android just reported the buds' link, so the link check is not needed.
                val fromLink = intent.getBooleanExtra(EXTRA_FROM_LINK, false)
                val delayMs = intent.getLongExtra(EXTRA_DELAY_MS, 0L)
                // A delayed connect is the ACL fallback (KeepAliveReceiver): the audio-profile
                // broadcast normally connects first, and then this finds us connected and does nothing.
                if (intent.getBooleanExtra(EXTRA_RESTART, false)) {
                    // Posted, so the listeners get the disconnect before the new connect starts.
                    manager?.disconnect()
                    handler.post { forceConnect(withAudio, user, fromLink) }
                } else if (delayMs > 0) {
                    aclConnect?.let { handler.removeCallbacks(it) }
                    val run = Runnable { aclConnect = null; forceConnect(withAudio, user, fromLink) }
                    aclConnect = run
                    handler.postDelayed(run, delayMs)
                } else {
                    forceConnect(withAudio, user, fromLink)
                }
            }""",
        """            ACTION_QUICK_SYNC -> {
                quickSyncActive = true
                cancelDetachedNotification()
                val fromLink = intent.getBooleanExtra(EXTRA_FROM_LINK, true)
                val delayMs = intent.getLongExtra(EXTRA_DELAY_MS, 0L)
                scheduleQuickSyncTimeout()
                if (delayMs > 0) {
                    aclConnect?.let { handler.removeCallbacks(it) }
                    val run = Runnable { aclConnect = null; forceConnect(withAudio = false, user = false, fromLink = fromLink) }
                    aclConnect = run
                    handler.postDelayed(run, delayMs)
                } else {
                    forceConnect(withAudio = false, user = false, fromLink = fromLink)
                }
            }
            ACTION_FORCE_CONNECT -> {
                val withAudio = intent.getBooleanExtra(EXTRA_WITH_AUDIO, false)
                val user = intent.getBooleanExtra(EXTRA_USER_CONNECT, false)
                val fromLink = intent.getBooleanExtra(EXTRA_FROM_LINK, false)
                val delayMs = intent.getLongExtra(EXTRA_DELAY_MS, 0L)
                if (intent.getBooleanExtra(EXTRA_RESTART, false)) {
                    manager?.disconnect()
                    handler.post { forceConnect(withAudio, user, fromLink) }
                } else if (delayMs > 0) {
                    aclConnect?.let { handler.removeCallbacks(it) }
                    val run = Runnable { aclConnect = null; forceConnect(withAudio, user, fromLink) }
                    aclConnect = run
                    handler.postDelayed(run, delayMs)
                } else {
                    forceConnect(withAudio, user, fromLink)
                }
            }""",
    )
    _replace_once(
        root,
        svc_rel,
        """        // Whatever started us (a connect, a widget), the link gets [IDLE_MS] to come up.
        scheduleIdleCheck(IDLE_MS)
        return START_STICKY""",
        """        scheduleIdleCheck(if (quickSyncActive) QUICK_SYNC_TIMEOUT_MS else IDLE_MS)
        return if (backgroundAllowed(this)) START_STICKY else START_NOT_STICKY""",
    )
    _replace_once(
        root,
        svc_rel,
        """    private fun buildNotification(): Notification {
        val open = android.app.PendingIntent.getActivity(this, 0,
            Intent(this, com.spizganed.quickbuds.ui.MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            android.app.PendingIntent.FLAG_UPDATE_CURRENT or android.app.PendingIntent.FLAG_IMMUTABLE)
        val full = fullNotification()
        val b = Notification.Builder(this, if (full) CHANNEL_FULL_ID else CHANNEL_ID)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.settings_background_title))
            .setSmallIcon(R.drawable.ic_stat_buds)
            .setContentIntent(open)
            .setOngoing(lockNotification())
            .setDeleteIntent(android.app.PendingIntent.getBroadcast(this, 1,
                Intent(ACTION_NOTIF_DISMISSED).setPackage(packageName), android.app.PendingIntent.FLAG_IMMUTABLE))
            .setShowWhen(false)
        val st = WidgetStateStore.read(this)
        val levels = intArrayOf(st.leftBattery, st.caseBattery, st.rightBattery)
        val known = levels.any { it >= 0 }
        chipShown = false
        if (android.os.Build.VERSION.SDK_INT >= 36 && liveChip() && (goodbye || (st.connected && linkUp()))) {
            // Live update (Android 16+): a promoted notification needs a standard style, so no rings. The chip shows chipText.
            // "– –" while the levels are not read yet (connect) and for 1 s after a disconnect.
            if (known && !goodbye) {
                val neck = com.spizganed.quickbuds.protocol.ModelCatalog.profile(this).oneButton
                val names = intArrayOf(if (neck) R.string.problem_cat_battery else R.string.status_left, R.string.status_case, R.string.status_right)
                val text = (if (neck) listOf(0) else (0..2).toList()).filter { levels[it] >= 0 }.joinToString("  ") { "${getString(names[it])} ${levels[it]}%" }
                b.setStyle(Notification.BigTextStyle().bigText(text)).setContentText(text)
            }
            b.setOngoing(true)
            val chip = if (known && !goodbye) chipText(st) else "– –"
            if (chip != null) {
                chipShown = !goodbye
                b.setShortCriticalText(chip)
                // Notification.Builder.setRequestPromotedOngoing is missing on Android 16.0; the extra is the same flag.
                b.extras.putBoolean("android.requestPromotedOngoing", true)
            }
        } else if (full && st.connected && linkUp() && levels.any { it >= 0 }) {
            val v = android.widget.RemoteViews(packageName, R.layout.notification_battery)
            val rings = intArrayOf(R.id.n_ring_l, R.id.n_ring_c, R.id.n_ring_r)
            val pcts = intArrayOf(R.id.n_pct_l, R.id.n_pct_c, R.id.n_pct_r)
            // A neckband: one ring with its own glyph and the left level, no wear state (report 223).
            val neck = com.spizganed.quickbuds.protocol.ModelCatalog.profile(this).oneButton
            val names = intArrayOf(if (neck) R.string.problem_cat_battery else R.string.status_left, R.string.status_case, R.string.status_right)
            val statuses = if (neck) intArrayOf(-1, -1, -1) else intArrayOf(st.leftStatus, -1, st.rightStatus)
            v.setViewVisibility(R.id.n_col_c, if (neck) android.view.View.GONE else android.view.View.VISIBLE)
            v.setViewVisibility(R.id.n_col_r, if (neck) android.view.View.GONE else android.view.View.VISIBLE)
            for (slot in if (neck) listOf(0) else (0..2).toList()) {
                val glyph = if (neck) com.spizganed.quickbuds.widget.QuickBudsWidget.SLOT_NECK else slot
                v.setImageViewBitmap(rings[slot], com.spizganed.quickbuds.widget.QuickBudsWidget.notificationRing(this, levels[slot], glyph, statuses[slot]))
                v.setTextViewText(pcts[slot], if (levels[slot] >= 0) "${levels[slot]}%" else "–")
                v.setContentDescription(rings[slot], getString(names[slot]))
            }
            b.setCustomContentView(v).setStyle(Notification.DecoratedCustomViewStyle())
        }
        if (st.connected && linkUp()) actions(st).forEach { b.addAction(it) }
        return b.build()
    }""",
        """    @Volatile private var quickSyncActive = false
    private val quickSyncFinish = Runnable { finishQuickSync() }

    private fun cancelDetachedNotification() {
        runCatching { getSystemService(NotificationManager::class.java).cancel(NOTIFICATION_SYNCED_ID) }
    }

    private fun scheduleQuickSyncSettle() {
        if (bindCount > 0 || backgroundAllowed(this)) return
        val waitMs = if (connectPopup?.isShowing == true) QUICK_SYNC_OVERLAY_SETTLE_MS else QUICK_SYNC_SETTLE_MS
        handler.removeCallbacks(quickSyncFinish)
        handler.postDelayed(quickSyncFinish, waitMs)
    }

    private fun scheduleQuickSyncTimeout() {
        if (bindCount > 0 || backgroundAllowed(this)) return
        handler.removeCallbacks(quickSyncFinish)
        handler.postDelayed(quickSyncFinish, QUICK_SYNC_TIMEOUT_MS)
    }

    private fun buildFastPairRemoteViews(
        mac: String?,
        deviceTitle: String,
        st: WidgetStateStore.State
    ): android.widget.RemoteViews {
        val v = android.widget.RemoteViews(packageName, R.layout.notification_battery)
        val rings = intArrayOf(R.id.n_ring_l, R.id.n_ring_c, R.id.n_ring_r)
        val batts = intArrayOf(R.id.n_batt_l, R.id.n_batt_c, R.id.n_batt_r)
        val pcts = intArrayOf(R.id.n_pct_l, R.id.n_pct_c, R.id.n_pct_r)
        val levels = intArrayOf(st.leftBattery, st.caseBattery, st.rightBattery)
        val resIds = intArrayOf(
            com.spizganed.quickbuds.ui.Air7ColorStore.leftDrawable(this, mac),
            com.spizganed.quickbuds.ui.Air7ColorStore.caseOpenDrawable(this, mac),
            com.spizganed.quickbuds.ui.Air7ColorStore.rightDrawable(this, mac)
        )
        v.setTextViewText(R.id.n_title, deviceTitle)
        v.setViewVisibility(R.id.n_col_c, android.view.View.VISIBLE)
        v.setViewVisibility(R.id.n_col_r, android.view.View.VISIBLE)
        for (slot in 0..2) {
            v.setImageViewBitmap(
                rings[slot],
                com.spizganed.quickbuds.ui.BudsNotificationRenderer.badgeBitmap(this, resIds[slot], isCase = (slot == 1))
            )
            v.setImageViewBitmap(
                batts[slot],
                com.spizganed.quickbuds.ui.BudsNotificationRenderer.batteryBitmap(this, levels[slot])
            )
            v.setTextViewText(pcts[slot], if (levels[slot] >= 0) "${levels[slot]}%" else "–")
        }
        return v
    }

    private var popupBannerShown = false
    private var popupBannerKey: String? = null

    private fun dismissPopupBanner() {
        popupBannerShown = false
        popupBannerKey = null
        runCatching { getSystemService(NotificationManager::class.java).cancel(NOTIFICATION_POPUP_ID) }
    }

    private fun showHeadsUpConnectionPopup(name: String, st: WidgetStateStore.State) {
        val key = "${st.leftBattery}/${st.caseBattery}/${st.rightBattery}"
        if (popupBannerShown && popupBannerKey == key) return
        popupBannerShown = true
        popupBannerKey = key
        createChannels()
        val mac = com.spizganed.quickbuds.ui.Air7ColorStore.activeMac(this)
        val open = android.app.PendingIntent.getActivity(
            this,
            4,
            Intent(this, com.spizganed.quickbuds.ui.MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            android.app.PendingIntent.FLAG_UPDATE_CURRENT or android.app.PendingIntent.FLAG_IMMUTABLE
        )
        val parts = listOfNotNull(
            st.leftBattery.takeIf { it >= 0 }?.let { "L $it%" },
            st.caseBattery.takeIf { it >= 0 }?.let { "Case $it%" },
            st.rightBattery.takeIf { it >= 0 }?.let { "R $it%" }
        ).joinToString(" · ")
        val rv = buildFastPairRemoteViews(mac, name, st)
        val notif = Notification.Builder(this, CHANNEL_POPUP_ID)
            .setContentTitle(name)
            .setContentText(parts)
            .setSmallIcon(R.drawable.ic_stat_buds)
            .setContentIntent(open)
            .setCategory(Notification.CATEGORY_STATUS)
            .setCustomContentView(rv)
            .setCustomBigContentView(rv)
            .setStyle(Notification.DecoratedCustomViewStyle())
            .setAutoCancel(true)
            .setOnlyAlertOnce(true)
            .setTimeoutAfter(POPUP_BANNER_MS)
            .build()
        runCatching { getSystemService(NotificationManager::class.java).notify(NOTIFICATION_POPUP_ID, notif) }
    }

    private fun postDetachedBatteryNotification() {
        val st = WidgetStateStore.read(this)
        val hasLevel = st.leftBattery >= 0 || st.caseBattery >= 0 || st.rightBattery >= 0
        if (!st.connected || !hasLevel) return
        createChannels()
        runCatching {
            getSystemService(NotificationManager::class.java)
                .notify(NOTIFICATION_SYNCED_ID, buildNotification(detached = true, stateOverride = st))
        }
    }

    private fun finishQuickSync() {
        quickSyncActive = false
        handler.removeCallbacks(quickSyncFinish)
        if (bindCount > 0 || backgroundAllowed(this)) return
        postDetachedBatteryNotification()
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    private fun buildNotification(
        detached: Boolean = false,
        stateOverride: WidgetStateStore.State? = null
    ): Notification {
        val open = android.app.PendingIntent.getActivity(this, 0,
            Intent(this, com.spizganed.quickbuds.ui.MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            android.app.PendingIntent.FLAG_UPDATE_CURRENT or android.app.PendingIntent.FLAG_IMMUTABLE)
        val full = fullNotification()
        val mac = com.spizganed.quickbuds.ui.Air7ColorStore.activeMac(this)
        val deviceTitle = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this, mac)
        val b = Notification.Builder(this, if (full || detached) CHANNEL_FULL_ID else CHANNEL_ID)
            .setContentTitle(deviceTitle)
            .setContentText(if (detached) "" else getString(R.string.settings_background_title))
            .setSmallIcon(R.drawable.ic_stat_buds)
            .setContentIntent(open)
            .setOngoing(if (detached) false else lockNotification())
            .setAutoCancel(false)
            .setOnlyAlertOnce(true)
            .setShowWhen(true)
        if (!detached) {
            b.setDeleteIntent(android.app.PendingIntent.getBroadcast(this, 1,
                Intent(ACTION_NOTIF_DISMISSED).setPackage(packageName), android.app.PendingIntent.FLAG_IMMUTABLE))
        }
        val st = stateOverride ?: WidgetStateStore.read(this)
        val levels = intArrayOf(st.leftBattery, st.caseBattery, st.rightBattery)
        val known = levels.any { it >= 0 }
        chipShown = false
        if (!detached && android.os.Build.VERSION.SDK_INT >= 36 && liveChip() && (goodbye || (st.connected && linkUp()))) {
            if (known && !goodbye) {
                val names = intArrayOf(R.string.status_left, R.string.status_case, R.string.status_right)
                val text = (0..2).filter { levels[it] >= 0 }.joinToString("  ") { "${getString(names[it])} ${levels[it]}%" }
                b.setStyle(Notification.BigTextStyle().bigText(text)).setContentText(text)
            }
            b.setOngoing(true)
            val chip = if (known && !goodbye) chipText(st) else "– –"
            if (chip != null) {
                chipShown = !goodbye
                b.setShortCriticalText(chip)
                b.extras.putBoolean("android.requestPromotedOngoing", true)
            }
        } else if (full && st.connected && (detached || linkUp()) && known) {
            val v = buildFastPairRemoteViews(mac, deviceTitle, st)
            b.setCustomContentView(v)
                .setCustomBigContentView(v)
                .setStyle(Notification.DecoratedCustomViewStyle())
        }
        if (!detached && st.connected && linkUp()) actions(st).forEach { b.addAction(it) }
        return b.build()
    }""",
    )
    _replace_once(
        root,
        svc_rel,
        """    private fun startForegroundService(): Boolean {
        createChannels()
        val notification = buildNotification()""",
        """    private fun startForegroundService(): Boolean {
        createChannels()
        cancelDetachedNotification()
        val notification = buildNotification()""",
    )
    _replace_once(
        root,
        svc_rel,
        """    override fun onBind(intent: Intent?): IBinder {
        statusLog("[SVC] onBind")
        bindCount++
        // Every screen can be the first one of a new service: with the background service off, the app stops the
        // service when it leaves the screen, and the person comes back to the same screen (report 388).
        forceConnect(withAudio = true)
        return binder
    }

    override fun onUnbind(intent: Intent?): Boolean {
        bindCount = (bindCount - 1).coerceAtLeast(0)
        if (bindCount == 0) scheduleIdleCheck(IDLE_MS)
        // True: a screen that binds again while the service runs gets onRebind. With false, Android hands out the
        // cached binder with no call, and bindCount stays 0 while a screen is open.
        return true
    }""",
        """    override fun onBind(intent: Intent?): IBinder {
        statusLog("[SVC] onBind")
        bindCount++
        quickSyncActive = false
        handler.removeCallbacks(quickSyncFinish)
        cancelDetachedNotification()
        forceConnect(withAudio = true)
        return binder
    }

    override fun onUnbind(intent: Intent?): Boolean {
        bindCount = (bindCount - 1).coerceAtLeast(0)
        if (bindCount == 0) {
            if (!backgroundAllowed(this)) scheduleQuickSyncSettle()
            else scheduleIdleCheck(IDLE_MS)
        }
        return true
    }""",
    )
    _replace_once(
        root,
        svc_rel,
        """    override fun onRebind(intent: Intent?) {
        statusLog("[SVC] onRebind")
        bindCount++
    }""",
        """    override fun onRebind(intent: Intent?) {
        statusLog("[SVC] onRebind")
        bindCount++
        quickSyncActive = false
        handler.removeCallbacks(quickSyncFinish)
        cancelDetachedNotification()
    }""",
    )
    _replace_once(
        root,
        svc_rel,
        """        // Close the RFCOMM link with the service: with the background service switched off,
        // leaving the app stops the service, and a live socket must not outlive it.
        try { manager?.close() } catch (e: Exception) { PacketLogger.error("service stop disconnect", e) }
        try { manager?.removeListener(this) } catch (_: Exception) {}
        try { unregisterReceiver(widgetCommandReceiver) } catch (_: Exception) {}
        try { unregisterReceiver(screenReceiver) } catch (_: Exception) {}
        try { unregisterReceiver(bluetoothStateReceiver) } catch (_: Exception) {}
        getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).unregisterOnSharedPreferenceChangeListener(prefListener)
        WidgetStateStore.removeListener(stateListener)
        // The listener is gone, so the disconnect above never reports here: the widgets would keep the old levels as live.
        if (WidgetStateStore.read(this).connected) WidgetStateStore.update(this) { it.connected = false }""",
        """        if (!backgroundAllowed(this)) postDetachedBatteryNotification()
        try { manager?.close() } catch (e: Exception) { PacketLogger.error("service stop disconnect", e) }
        try { manager?.removeListener(this) } catch (_: Exception) {}
        try { unregisterReceiver(widgetCommandReceiver) } catch (_: Exception) {}
        try { unregisterReceiver(screenReceiver) } catch (_: Exception) {}
        try { unregisterReceiver(bluetoothStateReceiver) } catch (_: Exception) {}
        getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).unregisterOnSharedPreferenceChangeListener(prefListener)
        WidgetStateStore.removeListener(stateListener)
        if (WidgetStateStore.read(this).connected) WidgetStateStore.update(this) { it.connected = false }""",
    )
    _replace_once(
        root,
        svc_rel,
        """        val name = ModelCatalog.current(this)?.name
            ?: prefs.getString(ModelCatalog.KEY_DEVICE_NAME, null)
            ?: getString(R.string.app_name)""",
        """        val name = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this)""",
    )
    _replace_once(
        root,
        svc_rel,
        """    override fun onReady() {
        manager?.let { com.spizganed.quickbuds.ui.ModelTestRestore.start(this, it) }
        if (pendingWidgetCommands.isEmpty()) return""",
        """    override fun onReady() {
        manager?.let { com.spizganed.quickbuds.ui.ModelTestRestore.start(this, it) }
        if (quickSyncActive && bindCount == 0 && !backgroundAllowed(this)) {
            val st = WidgetStateStore.read(this)
            if (st.leftBattery >= 0 || st.caseBattery >= 0 || st.rightBattery >= 0) scheduleQuickSyncSettle()
        }
        if (pendingWidgetCommands.isEmpty()) return""",
    )
    _replace_once(
        root,
        svc_rel,
        """        updateNotification()
        checkLowBattery(left, right, chargingLeft, chargingRight)
    }""",
        """        updateNotification()
        if (quickSyncActive && bindCount == 0 && !backgroundAllowed(this)) {
            postDetachedBatteryNotification()
            scheduleQuickSyncSettle()
        }
        checkLowBattery(left, right, chargingLeft, chargingRight)
    }""",
    )
    _replace_once(
        root,
        svc_rel,
        """            val name = ModelCatalog.current(this)?.name
                    ?: prefs.getString(ModelCatalog.KEY_DEVICE_NAME, null)
                ?: getString(R.string.app_name)""",
        """            val name = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this)""",
    )
    _replace_once(
        root,
        svc_rel,
        """        getSystemService(NotificationManager::class.java).createNotificationChannels(listOf(
            channel(CHANNEL_ID, getString(R.string.settings_background_title), NotificationManager.IMPORTANCE_MIN),
            channel(CHANNEL_FULL_ID, getString(R.string.problem_cat_battery), NotificationManager.IMPORTANCE_LOW)) +
            // Only Android 16 has the live update. It pops up, so it has high importance, with no sound.
            if (android.os.Build.VERSION.SDK_INT < 36) emptyList() else listOf(
                channel(CHANNEL_LIVE_ID, getString(R.string.settings_connect_popup_title), NotificationManager.IMPORTANCE_HIGH)
                    .apply { description = getString(R.string.settings_connect_popup_sub) }))""",
        """        val popupCh = channel(CHANNEL_POPUP_ID, getString(R.string.settings_connect_popup_title), NotificationManager.IMPORTANCE_HIGH)
            .apply { description = getString(R.string.settings_connect_popup_sub) }
        val channels = mutableListOf(
            channel(CHANNEL_ID, getString(R.string.settings_background_title), NotificationManager.IMPORTANCE_MIN),
            channel(CHANNEL_FULL_ID, getString(R.string.problem_cat_battery), NotificationManager.IMPORTANCE_LOW),
            popupCh
        )
        if (android.os.Build.VERSION.SDK_INT >= 36) {
            channels.add(
                channel(CHANNEL_LIVE_ID, getString(R.string.settings_connect_popup_title), NotificationManager.IMPORTANCE_HIGH)
                    .apply { description = getString(R.string.settings_connect_popup_sub) }
            )
        }
        getSystemService(NotificationManager::class.java).createNotificationChannels(channels)""",
    )
    _replace_once(
        root,
        svc_rel,
        """        if (!Settings.canDrawOverlays(this)) {
            // The status bar chip already shows the levels as a live update.
            if (android.os.Build.VERSION.SDK_INT >= 36 && liveUpdates(this) && !liveChip()) showLiveConnectionUpdate(name, st)
            return
        }""",
        """        if (!Settings.canDrawOverlays(this)) {
            if (android.os.Build.VERSION.SDK_INT >= 36 && liveUpdates(this) && !liveChip()) {
                showLiveConnectionUpdate(name, st)
            } else {
                showHeadsUpConnectionPopup(name, st)
            }
            return
        }""",
    )
    _replace_once(
        root,
        svc_rel,
        """        if (fromSleep) { svcLog("[SVC] Sleep: widget state kept"); dismissConnectPopup(); dismissLiveConnectionUpdate(); updateNotification(); return }""",
        """        if (fromSleep) { svcLog("[SVC] Sleep: widget state kept"); dismissConnectPopup(); dismissLiveConnectionUpdate(); dismissPopupBanner(); updateNotification(); return }""",
    )
    _replace_once(
        root,
        svc_rel,
        """        } else {
            connectPopupShown = false
            dismissLiveConnectionUpdate()
            dismissConnectPopup()""",
        """        } else {
            connectPopupShown = false
            dismissLiveConnectionUpdate()
            dismissPopupBanner()
            dismissConnectPopup()""",
    )
    _replace_once(
        root,
        svc_rel,
        """            val name = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this)
            showLiveConnectionUpdate(name, WidgetStateStore.read(this))
        }""",
        """            val name = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this)
            showLiveConnectionUpdate(name, WidgetStateStore.read(this))
        } else if (popupBannerShown) {
            val name = com.spizganed.quickbuds.ui.Air7ColorStore.displayTitle(this)
            showHeadsUpConnectionPopup(name, WidgetStateStore.read(this))
        }""",
    )
    _replace_once(
        root,
        svc_rel,
        '        const val ACTION_FORCE_CONNECT = "com.spizganed.quickbuds.FORCE_CONNECT"',
        '        private const val CHANNEL_POPUP_ID = "AirBuds7_ConnectPopup"\n'
        '        const val NOTIFICATION_POPUP_ID = 4\n'
        '        private const val POPUP_BANNER_MS = 6_500L\n'
        '        const val NOTIFICATION_SYNCED_ID = 3\n'
        '        const val ACTION_QUICK_SYNC = "com.spizganed.quickbuds.QUICK_SYNC"\n'
        '        private const val QUICK_SYNC_SETTLE_MS = 2_200L\n'
        '        private const val QUICK_SYNC_OVERLAY_SETTLE_MS = 6_500L\n'
        '        private const val QUICK_SYNC_TIMEOUT_MS = 14_000L\n'
        '        const val ACTION_FORCE_CONNECT = "com.spizganed.quickbuds.FORCE_CONNECT"',
    )
    _replace_once(
        root,
        svc_rel,
        """        fun backgroundAllowed(c: Context) =
            c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE).getBoolean(PREF_BACKGROUND, true)""",
        """        fun backgroundAllowed(c: Context) =
            c.getSharedPreferences(ThemeRes.PREFS_NAME, Context.MODE_PRIVATE).getBoolean(PREF_BACKGROUND, false)""",
    )


def _patch_main_activity(root: Path) -> None:
    rel = "app/src/main/kotlin/com/spizganed/quickbuds/ui/MainActivity.kt"

    # Force pure OLED Black defaults (air7OledCleanV6) & never let PaletteStore auto-flip to light mode
    _replace_once(
        root,
        rel,
        """        val air7Look = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!air7Look.getBoolean("air7OledCleanV5", false)) {
            air7Look.edit()
                .putBoolean("styleNothing", false)
                .putBoolean("styleGlass", false)
                .putString("paletteActive", PaletteStore.OLED)
                .putBoolean("paletteAuto", false)
                .putBoolean("paletteWallpaper", false)
                .remove("paletteAccentLast")
                .remove("paletteAccent_oled")
                .putBoolean("air7OledCleanV5", true)
                .apply()
            ThemeRes.invalidate()
        }
        val connectPrefs = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!connectPrefs.getBoolean("air7ConnectUiV1", false)) {
            connectPrefs.edit()
                .putBoolean("styleNothing", false)
                .putBoolean("styleGlass", false)
                .putBoolean("air7ConnectUiV1", true)
                .apply()
        }
        // Light mode uses White; dark mode uses the existing dark preset (OLED by default).
        PaletteStore.setAuto(this, true)""",
        """        val air7Look = getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE)
        if (!air7Look.getBoolean("air7OledCleanV6", false)) {
            air7Look.edit()
                .putBoolean("styleNothing", false)
                .putBoolean("styleGlass", false)
                .putString("paletteActive", PaletteStore.OLED)
                .putBoolean("paletteAuto", false)
                .putBoolean("paletteWallpaper", false)
                .remove("paletteAccentLast")
                .remove("paletteAccent_oled")
                .putBoolean("air7ConnectUiV1", true)
                .putBoolean("air7OledCleanV6", true)
                .apply()
            ThemeRes.invalidate()
        }
        PaletteStore.setAuto(this, false)""",
    )

    # Remove Golden Sound legacy references in MainActivity
    _replace_once(
        root,
        rel,
        "        if (!connected) { hiresSwitch?.snapFromBuds(false); spatialSwitch?.snapFromBuds(false); goldenSwitch?.snapFromBuds(false); windSwitch?.snapFromBuds(false) }",
        "        if (!connected) { hiresSwitch?.snapFromBuds(false); spatialSwitch?.snapFromBuds(false); windSwitch?.snapFromBuds(false) }",
    )
    _replace_once(
        root,
        rel,
        """        states[Feature.GOLDEN_SOUND]?.let { v ->
            goldenSwitch?.let { setSwitchFromBuds(it, v == 1) }
        }
""",
        "",
    )
    _replace_once(
        root,
        rel,
        "            Feature.GOLDEN_SOUND -> { sw = goldenSwitch; sub = goldenSubtitle }\n",
        "",
    )
    _replace_once(
        root,
        rel,
        "            Feature.GOLDEN_SOUND -> sub?.setText(R.string.row_golden_sub)\n",
        "",
    )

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
        )
        refreshAir7ColorUi()""",
    )

    # Remove dev tools, UsagePing, SupportAsk, ModelTestActivity & ReportActivity references from MainActivity
    main_p = root / rel
    main_s = main_p.read_text(encoding="utf-8")
    for dead_line in (
        "    private lateinit var btnDevTools: ImageButton\n",
        "        UsagePing.send(this)\n",
        "        btnDevTools = findViewById<ImageButton>(R.id.btnDevTools)\n",
        "        // Settings › Developer › Dev tools button (default on).\n",
        "        btnDevTools.visibility = View.GONE\n",
        "    /** Asks [maybeAskTest] a little later, once the connect's reads (model, `0x810D`) are in. */\n",
        "            if (!isFinishing && !isDestroyed && ::manager.isInitialized && manager.isConnected()) SupportAsk.maybeShow(this)\n",
    ):
        main_s = main_s.replace(dead_line, "")
    main_s = main_s.replace(
        """        btnDevTools.setOnClickListener {
            startActivity(Intent(this, DevToolsActivity::class.java))
        }""",
        "",
    )
    main_s = main_s.replace(
        "    private val askTest = Runnable { askTestPending = false; maybeShowReply(); maybeAskTest(); maybeAnnounceIssues(); maybeAnnounceLink() }",
        "    private val askTest = Runnable { askTestPending = false; maybeAnnounceIssues(); maybeAnnounceLink() }",
    )
    main_s = main_s.replace(
        """    /** The developer's reply to a report of this install ([UsagePing.takeReply]); shown once, before the other prompts. */
    private fun maybeShowReply() {
        if (!claimPrompt()) return
        val text = UsagePing.takeReply(this) ?: run { promptShown = false; return }
        ConfirmDialog.show(this, getString(R.string.reply_title), text, getString(R.string.welcome_done), cancelRes = null)
    }""",
        "",
    )
    main_s = main_s.replace(
        """    /** Once per model: connected buds with a feature shown that no owner confirmed ([ModelTest]). */
    private fun maybeAskTest() {
        if (!WidgetStateStore.read(this).connected || !ModelTest.shouldAsk(this) || !claimPrompt()) return
        ModelTest.markAsked(this)
        ConfirmDialog.show(
            this, getString(R.string.report_title), getString(R.string.test_ask_body),
            getString(R.string.test_title), R.string.test_ask_later
        ) { startActivity(Intent(this, ModelTestActivity::class.java)) }
    }""",
        "",
    )
    main_s = main_s.replace(
        """        sheet.title(getString(R.string.crash_title))
            .message(getString(R.string.crash_saved_to))
            .content(scroll)
            .confirm(getString(R.string.problem_send)) {
                sheet.close()
                startActivity(Intent(this, ReportActivity::class.java).putExtra(ReportActivity.EXTRA_CRASH, report))
            }
            .cancel(getString(R.string.crash_share)) {
                startActivity(Intent.createChooser(CrashLogger.shareIntent(this, report), getString(R.string.crash_share_title)))
            }""",
        """        sheet.title(getString(R.string.crash_title))
            .message(getString(R.string.crash_saved_to))
            .content(scroll)
            .confirm(getString(R.string.crash_share)) {
                sheet.close()
                startActivity(Intent.createChooser(CrashLogger.shareIntent(this, report), getString(R.string.crash_share_title)))
            }
            .cancel(getString(R.string.dialog_cancel)) { sheet.close() }""",
    )
    main_s = main_s.replace(
        """    private fun showModelName() {
        deviceNameText.text = ModelCatalog.current(this)?.name
            ?: getSharedPreferences(ThemeRes.PREFS_NAME, MODE_PRIVATE).getString(ModelCatalog.KEY_DEVICE_NAME, null)
            ?: getString(R.string.default_device_name)
    }""",
        """    private fun showModelName() {
        deviceNameText.text = Air7ColorStore.displayTitle(this)
    }""",
    )
    main_p.write_text(main_s, encoding="utf-8")
    _replace_once(
        root,
        rel,
        """    private fun applyThemeTints() {
        ThemeRes.screenPadding(mainLayout)
        // The bottom padding belongs to the scrolling content, not to the screen: a card scrolls under the edge instead of being
        // cut off above a gap, and the last card clears the system bar.
        val scroll = findViewById<android.widget.ScrollView>(R.id.mainScroll)
        scroll.clipToPadding = false
        androidx.core.view.ViewCompat.setOnApplyWindowInsetsListener(mainLayout) { v, insets ->
            val bars = insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.systemBars())
            val side = ThemeRes.dp(this, 16f)
            v.setPadding(side + bars.left, ThemeRes.dp(this, 16f) + bars.top, side + bars.right, 0)
            scroll.setPadding(0, 0, 0, ThemeRes.dp(this, 20f) + bars.bottom)
            insets
        }
        connPill.background = ThemeRes.ripple(this, ThemeRes.iconButton(this, 16f))
        btnDevTools.background = ThemeRes.ripple(this, ThemeRes.iconButton(this))
        btnSettings.background = ThemeRes.ripple(this, ThemeRes.iconButton(this))
        batteryCard.background = ThemeRes.group(this)
        featureList.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)
        featureList.clipToOutline = false
        val nothingSurface = android.graphics.Color.rgb(20, 20, 20)
        findViewById<View>(R.id.batteryCard).background = ThemeRes.card(this, 22f, nothingSurface, true)
        findViewById<View>(R.id.spatialCard).background = ThemeRes.card(this, 22f, nothingSurface, true)
        SettingRowFactory.noiseCard(ancRow)
        applyConnectUiTheme()
        ancRow.background = ThemeRes.card(this, 22f, android.graphics.Color.rgb(20, 20, 20), true)
        connText.typeface = ThemeRes.medium(this)
        deviceNameText.typeface = ThemeRes.medium(this)
        // Material: header icons in on-surface-variant, as Google's icon buttons.
        val headerIcon = ThemeRes.color(this, if (ThemeRes.material(this)) R.attr.appColorTextSecondary else R.attr.appColorAccent)
        btnDevTools.setImageDrawable(ThemeRes.tint(this, R.drawable.ic_dev_tools, headerIcon))
        btnSettings.setImageDrawable(ThemeRes.tint(this, R.drawable.ic_settings_cog, headerIcon))
    }""",
        """    private fun applyThemeTints() {
        val scroll = findViewById<android.widget.ScrollView>(R.id.mainScroll)
        scroll.clipToPadding = false
        androidx.core.view.ViewCompat.setOnApplyWindowInsetsListener(mainLayout) { v, insets ->
            val bars = insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.systemBars())
            v.setPadding(bars.left, bars.top, bars.right, 0)
            scroll.setPadding(0, 0, 0, 0)
            findViewById<View>(R.id.air7BottomNav)?.let { nav ->
                val lp = nav.layoutParams
                val baseH = ThemeRes.dp(this@MainActivity, 60f)
                if (lp != null && lp.height != baseH + bars.bottom) {
                    lp.height = baseH + bars.bottom
                    nav.layoutParams = lp
                }
                nav.setPadding(0, 0, 0, bars.bottom)
            }
            insets
        }
        androidx.core.view.ViewCompat.requestApplyInsets(mainLayout)
        batteryCard.setBackgroundResource(R.drawable.air7_oled_card)
        featureList.background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)
        featureList.clipToOutline = false
        applyConnectUiTheme()
        connText.typeface = ThemeRes.medium(this)
        deviceNameText.typeface = ThemeRes.medium(this)
        btnSettings.setImageResource(R.drawable.ic_air7_more_vert)
        btnSettings.setColorFilter(android.graphics.Color.WHITE)
        refreshAir7ColorUi()
    }""",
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
        """        val oledText = android.graphics.Color.WHITE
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
        """        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            val states = arrayOf(intArrayOf(android.R.attr.state_checked), intArrayOf())
            val thumbChecked = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.BLACK
            val thumbOff = if (p.isLight) android.graphics.Color.WHITE else android.graphics.Color.LTGRAY
            val trackChecked = if (p.isLight) android.graphics.Color.BLACK else android.graphics.Color.WHITE
            val trackOff = if (p.isLight) android.graphics.Color.LTGRAY else android.graphics.Color.DKGRAY
            thumbTintList = android.content.res.ColorStateList(states, intArrayOf(thumbChecked, thumbOff))
            trackTintList = android.content.res.ColorStateList(states, intArrayOf(trackChecked, trackOff))
        }""",
        """        findViewById<android.widget.Switch>(R.id.bluetoothSwitch).apply {
            applySamsungStyle(android.graphics.Color.rgb(217, 48, 37))
        }""",
    )

    _replace_once(
        root,
        rel,
        """        findViewById<View>(R.id.moreControls).background = ThemeRes.card(this, 20f, connectCardFill, true)
        findViewById<View>(R.id.featureList).background = ThemeRes.card(this, 20f, connectCardFill, true)""",
        """        findViewById<View>(R.id.moreControls).background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)
        findViewById<View>(R.id.featureList).background = android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT)""",
    )

    # 3-Node Connected Rail active/inactive painting (solid white glowing circle + crisp outline; works immediately on tap!)
    _replace_once(
        root,
        rel,
        """    private fun paintConnectModes(mode: String) {
        val p = ThemeRes.palette(this)
        val active = if (connectedUi != true) "" else when (mode) {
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
            val selected = connectedUi == true && key == active
            val button = findViewById<ImageButton>(buttonId)
            button.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (selected) selectedFill else idleFill)
            }
            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) p.text else p.textSecondary)
                typeface = if (selected) ThemeRes.medium(this@MainActivity) else ThemeRes.regular(this@MainActivity)
            }
        }
    }""",
        """    private fun paintConnectModes(mode: String) {
        val isOnline = (connectedUi == true) || WidgetStateStore.read(this).connected
        val active = if (!isOnline) "" else when {
            ancAwaitingPick -> "anc"
            mode == "Transparency" -> "transparency"
            mode == "Off" -> "off"
            else -> "anc"
        }
        val selectedFill = android.graphics.Color.WHITE
        val idleFill = android.graphics.Color.rgb(13, 13, 15)
        val selectedIcon = android.graphics.Color.rgb(10, 10, 12)
        val idleIcon = android.graphics.Color.rgb(142, 142, 147)
        val modes = listOf(
            Triple("anc", R.id.modeAnc, R.id.modeLabelAnc),
            Triple("transparency", R.id.modeTransparency, R.id.modeLabelTransparency),
            Triple("off", R.id.modeOff, R.id.modeLabelOff)
        )
        modes.forEach { (key, buttonId, labelId) ->
            val selected = isOnline && key == active
            val button = findViewById<ImageButton>(buttonId)
            button.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(if (selected) selectedFill else idleFill)
                if (!selected) setStroke(ThemeRes.dp(this@MainActivity, 1f), android.graphics.Color.rgb(44, 44, 50))
            }
            button.setColorFilter(if (selected) selectedIcon else idleIcon)
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = if (selected) android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL) else android.graphics.Typeface.DEFAULT
            }
        }
    }""",
    )

    # Segmented 4-level ANC Strength Bar — exact match to website & hides cleanly when Off or Transparency is active
    _replace_once(
        root,
        rel,
        """    private fun paintConnectLevels(mode: String) {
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
            val selected = connectedUi == true && mode == target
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
    }""",
        """    private fun paintConnectLevels(mode: String) {
        val isOnline = (connectedUi == true) || WidgetStateStore.read(this).connected
        val showLevels = !isOnline || ancAwaitingPick || (mode != "Off" && mode != "Transparency")
        findViewById<View>(R.id.ancLevelsRow)?.visibility =
            if (showLevels) View.VISIBLE else View.GONE
        val activeBar = android.graphics.Color.rgb(42, 42, 47)
        val idleBar = android.graphics.Color.TRANSPARENT
        val options = listOf(
            Triple("ANC-Light", R.id.levelBarLow, R.id.levelLabelLow),
            Triple("ANC-Medium", R.id.levelBarMid, R.id.levelLabelMid),
            Triple("ANC-Deep", R.id.levelBarHigh, R.id.levelLabelHigh),
            Triple(AncModes.SMART, R.id.levelBarAdaptive, R.id.levelLabelAdaptive)
        )
        options.forEach { (target, barId, labelId) ->
            val selected = isOnline && mode == target
            val bar = findViewById<View>(barId)
            bar.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.RECTANGLE
                cornerRadius = ThemeRes.dp(this@MainActivity, 10f).toFloat()
                setColor(if (selected) activeBar else idleBar)
            }
            findViewById<TextView>(labelId).apply {
                setTextColor(if (selected) android.graphics.Color.WHITE else android.graphics.Color.rgb(142, 142, 147))
                typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            }
        }
    }""",
    )

    # Optimistic immediate glow when tapping Active Noise Canceling / Off / Ambient Sound / Mild..AUTO
    _replace_once(
        root,
        rel,
        """    private fun selectAnc(mode: String) {
        if (!::manager.isInitialized) return
        ancAwaitingPick = false
        manager.sendAnc(mode)
    }""",
        """    private fun selectAnc(mode: String) {
        if (!::manager.isInitialized) return
        ancAwaitingPick = false
        activeAncMode = mode
        paintConnectModes(mode)
        paintConnectLevels(mode)
        manager.sendAnc(mode)
    }""",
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

        // Bind real Air7 feature switches with native canvas Samsung One UI switches (zero Golden Sound)
        fun bindSwitch(id: Int, onColor: Int, onChange: (Boolean) -> Unit) {
            findViewById<Switch>(id)?.apply {
                applySamsungStyle(onColor)
                setOnCheckedChangeListener { _, checked ->
                    if (!air7Syncing) runWhenConnected { onChange(checked) }
                }
            }
        }
        val samsungBlue = android.graphics.Color.rgb(45, 130, 255)
        val samsungGreen = android.graphics.Color.rgb(7, 181, 82)
        bindSwitch(R.id.air7WindSwitch, samsungBlue) { on -> manager.setFeature(Feature.WIND_NOISE, on) }
        bindSwitch(R.id.air7SpatialSwitch, samsungBlue) { on -> setSpatial(if (on) 1 else 0) }
        bindSwitch(R.id.air7VolumeSwitch, samsungBlue) { on -> manager.setFeature(Feature.VOCAL_ENHANCE, on) }
        bindSwitch(R.id.air7WearSwitch, samsungGreen) { on -> manager.setFeature(Feature.AUTO_PLAY_PAUSE, on) }
        bindSwitch(R.id.air7GameSwitch, samsungGreen) { on -> toggleGameMode(on) }
        bindSwitch(R.id.air7AutoAnswerSwitch, samsungGreen) { on -> manager.setFeature(Feature.AUTO_ANSWER, on) }
        bindSwitch(R.id.air7HiresSwitch, samsungBlue) { on -> manager.setFeature(Feature.HIRES_CODEC, on) }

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
        findViewById<View>(R.id.air7SwatchGreen)?.setOnClickListener {
            Air7ColorStore.setColor(this, Air7ColorStore.COLOR_GREEN)
            refreshAir7ColorUi()
            if (::manager.isInitialized && manager.isConnected()) BudsService.setAncConnectPending(this, false)
        }
        findViewById<View>(R.id.air7SwatchTitan)?.setOnClickListener {
            Air7ColorStore.setColor(this, Air7ColorStore.COLOR_TITAN)
            refreshAir7ColorUi()
        }
        findViewById<View>(R.id.air7PairSwitchBtn)?.setOnClickListener {
            val pairs = Air7ColorStore.knownPairs(this)
            if (pairs.size > 1) {
                val active = Air7ColorStore.activeMac(this)
                val sheet = BottomSheetDialog(this)
                sheet.title("Switch realme Buds Air7 pair")
                    .message("Each physical pair is tracked by its unique Bluetooth address.")
                    .items(pairs.map { pair ->
                        val suffix = pair.mac.takeLast(5)
                        BottomSheetDialog.Item(
                            "${pair.alias} · ${Air7ColorStore.colorLabel(pair.color)} ($suffix)",
                            selected = pair.mac == active
                        ) {
                            Air7ColorStore.setActiveMac(this, pair.mac)
                            refreshAir7ColorUi()
                            toggleConnection(false)
                        }
                    })
                    .cancel(getString(R.string.dialog_cancel)) { sheet.close() }
                    .show()
            }
        }
        refreshAir7ColorUi()
    }

    private fun refreshAir7ColorUi() {
        val mac = Air7ColorStore.activeMac(this)
        val color = Air7ColorStore.colorFor(this, mac)
        val titan = color == Air7ColorStore.COLOR_TITAN
        findViewById<ImageView>(R.id.air7HeroPairImage)?.setImageResource(Air7ColorStore.pairDrawable(this, mac))
        findViewById<ImageView>(R.id.air7LeftBudImage)?.setImageResource(Air7ColorStore.leftDrawable(this, mac))
        findViewById<ImageView>(R.id.air7RightBudImage)?.setImageResource(Air7ColorStore.rightDrawable(this, mac))
        findViewById<ImageView>(R.id.air7CaseOpenImage)?.setImageResource(Air7ColorStore.caseOpenDrawable(this, mac))
        findViewById<ImageView>(R.id.air7CaseClosedImage)?.setImageResource(Air7ColorStore.caseClosedDrawable(this, mac))

        val title = Air7ColorStore.displayTitle(this, mac)
        deviceNameText.text = title
        findViewById<TextView>(R.id.air7ModelNameValue)?.text = title

        val macShort = mac?.takeLast(5)
        findViewById<TextView>(R.id.air7ColorSubtitle)?.text =
            if (macShort != null) "${Air7ColorStore.colorLabel(color)} · BT $macShort"
            else Air7ColorStore.colorLabel(color)

        val dp2 = ThemeRes.dp(this, 2f)
        fun paintSwatch(viewId: Int, fillHex: Int, active: Boolean) {
            findViewById<View>(viewId)?.background = android.graphics.drawable.GradientDrawable().apply {
                shape = android.graphics.drawable.GradientDrawable.OVAL
                setColor(fillHex)
                setStroke(
                    if (active) dp2 else ThemeRes.dp(this@MainActivity, 1f),
                    if (active) android.graphics.Color.WHITE else android.graphics.Color.rgb(58, 58, 64)
                )
            }
        }
        paintSwatch(R.id.air7SwatchGreen, android.graphics.Color.rgb(108, 140, 126), !titan)
        paintSwatch(R.id.air7SwatchTitan, android.graphics.Color.rgb(112, 118, 124), titan)

        val pairs = Air7ColorStore.knownPairs(this)
        findViewById<View>(R.id.air7PairSwitchRow)?.visibility =
            if (pairs.size > 1) View.VISIBLE else View.GONE
        findViewById<TextView>(R.id.air7PairSwitchLabel)?.text =
            "${pairs.size} paired Air7 sets · ${macShort ?: "--"}"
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
    _write_samsung_switch_kt(root)
    _write_air7_color_store_kt(root)
    _write_notification_renderer_kt(root)
    _write_connect_popup_kt(root)
    _write_activity_main_xml(root)
    _patch_theme_res(root)
    _patch_settings_and_subscreens(root)
    _patch_bluetooth_and_notifications(root)
    _patch_main_activity(root)

    # Remove unused legacy screens (developer tools, bug reporter, model test activity, theme switcher)
    for dead_rel in (
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/DevToolsActivity.kt",
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/ReportActivity.kt",
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/ModelTestActivity.kt",
        "app/src/main/kotlin/com/spizganed/quickbuds/ui/ThemeActivity.kt",
    ):
        dead_p = root / dead_rel
        if dead_p.exists():
            dead_p.unlink()


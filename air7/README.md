# AirBuds 7 Control

A dedicated Android companion app for **realme Buds Air7 only**.

This app is built from the Android implementation in [QuickBuds](https://github.com/spizganed/QuickBuds), pinned to commit `55cf5122086af59b6edc53b8bb29be1e088d6a5e`. QuickBuds is licensed under GPL-3.0-or-later. The original copyright notices and licence files are retained in the generated source bundle; changes to the derivative app are distributed under the same licence.

## Device lock

The build preparation script keeps only the realme Buds Air7 profile with product ID `064812`. It excludes the realme Buds Air7 Pro (`064C12`), all other OnePlus/OPPO/realme/DIZO profiles, and the Soundcore catalogue. The model picker therefore offers Automatic detection and the Air7 profile only.

The Android package is `com.liveshine.airbuds7`, so it installs separately from QuickBuds and from the Widget Studio app.

## Preserved Air7 controls

- Left/right earbud and case battery, connection state and wear detection.
- Noise control: Off, ANC levels, Adaptive and Transparency, plus wind-noise reduction.
- Equalizer presets, custom EQ and bass controls.
- Low-latency/game mode, high-quality audio / LHDC and 3D audio.
- Hearing profile / hearing test and ear-tip fit test where the earbuds expose them.
- Left/right gesture assignments, wear detection and dual connection.
- Find my earbuds, firmware/status information and model diagnostics.
- Home-screen battery/control widgets, Quick Settings tiles, notifications and battery warnings.
- App themes, layouts, languages, setup guide and Tasker/MacroDroid/Automate integration.

The app retains the upstream feature gates and read-back behaviour. A control is shown only when the Air7 profile and the connected earbuds advertise the corresponding capability. Firmware updates are deliberately not included.

## UI overlay (`air7/samsung_oled_ui.py`)

`prune.py` applies `samsung_oled_ui.py`, bundling multi-density Lanczos-smoothed transparent realme Buds Air7 renders (`air7/assets/{nodpi,xhdpi,xxhdpi,xxxhdpi}/buds_air7_*.png`) into `res/drawable-{nodpi,xhdpi,xxhdpi,xxxhdpi}/` for sharp edges on every screen density. It disables the inherited Nothing OS dot-matrix font, dotted borders, and dotted switches globally via `ThemeRes.kt` and `themes.xml`, and replaces `activity_main.xml` with the clean pure `#000000` OLED 3-tab companion UI (`Sound` | `System` | `Status` bottom navigation bar, floating pair hero card with proportional `L`/`CASE`/`R` bars, 3-node Noise Controls rail + 4-level ANC strength bar, animated circular `EqDialView` rotary dial, L/R Touch Sensor cards, solid blue/green/red pill switches, open/closed charging case Status tab, and real `FindBudsSheet`/`FitTestSheet`/`DualDeviceActivity` launchers). Non-Air7 elements are omitted.

## Privacy and updates

Install-count telemetry is **off by default**. The existing optional install counter, when explicitly enabled, contacts the upstream QuickBuds project and sends app version plus a random install ID; it does not send earbud data. Diagnostic reports are also sent only after the user taps Send, and go to the upstream QuickBuds report service.

Automatic update checks are **on by default** and can be disabled in Privacy & updates. The Nothing-style home screen checks this repository while the app is open and shows an Update available card with Update now / Later actions. A six-hour background job can also post a notification. The updater accepts only releases named `AirBuds 7 Control ...` with tags beginning `airbuds7-v` from this repository; Widget Studio and QuickBuds releases are ignored. Before opening Android's installer it verifies the APK SHA-256, package ID and signing certificate against the installed app.

## Independent build and signing

The workflow in `.github/workflows/build-airbuds7.yml` fetches the pinned QuickBuds source, applies the Air7-only preparation and pruning scripts, builds the OPPO/realme Rust Bluetooth engine for ARM64 and ARMv7, runs Android lint, builds a minified/resource-shrunk APK, publishes a Buds-only GitHub Release (`airbuds7-v1.0.x`) with the APK and SHA-256, and also uploads the APK/source/checksums as a GitHub Actions artifact.

The pruning stage removes the Soundcore and Samsung Rust modules from the compiled native library, their dedicated app screens and model-picker paths, and their model-specific state/report code. It keeps the shared OPPO/realme Bluetooth transport and Air7 profile-driven controls, including ANC, EQ/custom EQ, low-latency, spatial/LHDC where supported, gesture configuration, wear detection, dual connection, find-buds, widgets, Quick Settings tiles, notifications, diagnostics and app preferences. Resource shrinking removes unreferenced resources; the language resources are retained.

**This repository does not use Widget's keystore, password, Actions secrets, or signing files.** It has its own persistent CI debug signing key under `.github/keys/`. This makes APKs from successive CI runs update-compatible with each other and keeps the package separate from Widget Studio. The key is intentionally a *debug/test key*, not a production release certificate; do not use it to distribute a public Play Store release. The APK is for direct personal testing and sideloading.

The upstream unit-test suite currently contains five tests that assume the full multi-brand model catalogue. Because this app deliberately removes those profiles, those catalogue-dependent tests fail against the filtered app data. The workflow therefore runs lint and the actual APK build rather than treating those upstream tests as an Air7-specific validation pass.

## Hardware validation

The user has confirmed that QuickBuds works with their realme Buds Air7. The derived APK still needs a fresh install and smoke test on the exact phone/earbud firmware after each build. Source/profile compatibility is not a substitute for testing each release on hardware.

## Licence

GPL-3.0-or-later. See the upstream `LICENSE` and retained notices in the generated source archive. The project is independent and is not affiliated with realme or HeyTap.

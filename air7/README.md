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

## Privacy and updates

Install-count telemetry is **off by default**. The existing optional install counter, when explicitly enabled, contacts the upstream QuickBuds project and sends app version plus a random install ID; it does not send earbud data. Diagnostic reports are also sent only after the user taps Send, and go to the upstream QuickBuds report service.

Automatic update checks are **off by default**. When enabled, the updater accepts only releases named `AirBuds 7 Control ...` with tags beginning `airbuds7-v` from this repository; Widget Studio and QuickBuds releases are ignored.

## Build

The workflow `.github/workflows/build-airbuds7.yml` builds the Android app from the pinned QuickBuds source, applies `prepare.py`, runs the upstream Android unit tests and lint, compiles the Rust Bluetooth engine for Android, and uploads the APK plus the complete modified source.

The workflow uses the encrypted signing key already maintained by this repository through the `WIDGETS_KEYSTORE_PASSWORD` Actions secret. If that secret is unavailable, it produces a debug-signed APK artifact instead; debug builds are not suitable for seamless in-place updates across separate CI runs.

## Hardware validation

The user has confirmed that QuickBuds works with their realme Buds Air7. The derived APK still needs a fresh install and smoke test on the exact phone/earbud firmware after each build. Source/profile compatibility is not a substitute for testing each release on hardware.

## Licence

GPL-3.0-or-later. See the upstream `LICENSE` and retained notices in the generated source archive. The project is independent and is not affiliated with realme or HeyTap.

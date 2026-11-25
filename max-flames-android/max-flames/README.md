# MAX FLAMES for Android

An offline-first Android FLAMES game built with Python and Kivy. The original `flames.py` calculation logic and `scenarios.py` templates are retained; `ui.py` is the archived CustomTkinter desktop interface and is excluded from Android packaging.

## Features

- Responsive, portrait Kivy interface with two profile cards and validation.
- Original FLAMES cancellation/elimination algorithm, including identical-name handling and Boy+Boy / Girl+Girl sibling labels.
- Ten randomized fictional future scenarios, with an explicit entertainment-only disclaimer.
- Results, copy/share actions, regenerate, settings persistence, sound controls, and an optional short startup sequence.
- No network permission or paid API. Profile values remain on-device.

## Branding asset status

The archive did not include the official Max Studios M logo. `assets/app_icon.png` and the startup screen currently use a generic flame motif, not a replica of the studio logo. Replace it with the authorized asset before publication. Place the supplied transparent logo at `assets/logo.png`, update `FlameMark` in `main.py` to display that image, and regenerate `assets/app_icon.png` from the approved branding. No official logo is claimed to be included.

## Local setup and tests

Use Python 3.10 or newer. Install Kivy and Plyer, then run:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Run logic tests without launching the UI:

```bash
python -m unittest discover -s tests -v
```

The app uses Kivy's standard widgets and scroll views so content can fit different portrait sizes. Validate appearance and keyboard behavior on physical Android devices before publishing. This workspace does not include an Android emulator or device, so device testing remains to be done.

## Android builds

Buildozer, Cython, OpenSSL development headers (for example, `libssl-dev`), a JDK, Android SDK and Android NDK are required. A recent Buildozer/python-for-android toolchain must support API 36. The spec sets `android.api = 36`, `android.minapi = 24`, and requests no Android permissions. Install Buildozer and Cython in the system/user Python environment, outside the app's `.venv`; python-for-android bootstraps dependencies with pip's user-site mode. Keep the `.venv` for local Kivy development only.

For a debug APK suitable for local installation/testing:

```bash
buildozer android debug
```

For a release Android App Bundle, provision a private release keystore and use Buildozer's release signing settings/environment. Do not commit signing passwords or the keystore. Then run:

```bash
buildozer android release
```

With `android.release_artifact = aab`, the release artifact is configured as an AAB. Verify the output under `bin/`, inspect its manifest/permissions and signature, and test it on a device before distribution. Google's [official target API policy](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en) requires new apps and updates to target Android 16 / API 36 starting August 31, 2026; confirm current Play Console requirements at submission time.

A signed Play release needs the owner's private signing credentials and should be signed by the publisher. Never upload a debug-signed APK to Google Play.

## Project structure

```text
max-flames/
├── main.py
├── flames.py
├── scenarios.py
├── ui.py                 # preserved desktop UI, not packaged for Android
├── ui.kv
├── sounds/               # short locally synthesized WAV effects
├── assets/
│   └── app_icon.png      # generic temporary app icon; replace with approved branding
├── tests/
├── requirements.txt
└── buildozer.spec
```

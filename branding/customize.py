#!/usr/bin/env python3
"""Apply the Ethos Agent branding to the pinned, GPL-licensed AntiGem source."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1]).resolve()
# 10 characters, like com.termux: the Termux component names are built from the package name
PACKAGE = "app.ethos1"
assert len(PACKAGE) == len("com.termux")

def replace(path, old, new):
    file = ROOT / path
    text = file.read_text()
    if old not in text:
        raise RuntimeError(f"Upstream changed: {path}: {old!r}")
    file.write_text(text.replace(old, new))

build = "app/build.gradle.kts"
replace(build, 'applicationId = "ai.antigem"', f'applicationId = "{PACKAGE}"')
replace(build, 'variant.applicationId.set("ai.antidev")', f'variant.applicationId.set("{PACKAGE}")')
for old, new in ((1236, 1250), (1237, 1251), (8767, 8770), (1238, 1252), (1239, 1253), (8768, 8771)):
    replace(build, f'"{old}"', f'"{new}"')
for setting in ("storePassword", "keyPassword"):
    replace(build, f'{setting} = "123456"', f'{setting} = System.getenv("ETHOS_KEYSTORE_PASSWORD")')
replace(build, 'keyAlias = "antigem"', 'keyAlias = "agentx"')
replace("termux-am-build/build.gradle.kts", r'\"ai.antigem\"', rf'\"{PACKAGE}\"')

# Explicit Termux component names must follow the relocated package name.
source = ROOT / "app/src/main/java/ai/antigem/app"
target = ROOT / ("app/src/main/java/" + PACKAGE.replace(".", "/") + "/app")
target.mkdir(parents=True, exist_ok=True)
for file in source.glob("*.kt"):
    text = file.read_text().replace("package ai.antigem.app", f"package {PACKAGE}.app")
    (target / file.name).write_text(text)
    file.unlink()
replace("app/src/main/java/ai/antigem/data/service/AntiGemService.kt",
        "ai.antigem.app.TermuxService::class.java", f"{PACKAGE}.app.TermuxService::class.java")
manifest = ROOT / "app/src/main/AndroidManifest.xml"
text = manifest.read_text()
text = re.sub(r'(<action android:name=")ai\.antigem\.app\.', r'\1${applicationId}.app.', text)
text = text.replace('android:name="ai.antigem.app.', f'android:name="{PACKAGE}.app.')
if '${applicationId}.app.reload_style' not in text:
    text = text.replace('<action android:name="${applicationId}.app.request_storage_permissions" />',
                        '<action android:name="${applicationId}.app.request_storage_permissions" />\n'
                        '                <action android:name="${applicationId}.app.reload_style" />')
manifest.write_text(text)

# Launcher labels. User-visible strings that say AntiGem become Ethos Agent (the app's name is the only
# product name in them; package names, ids and paths are untouched because they do not contain AntiGem).
for variant, label in (("main", "Ethos Agent"), ("debug", "Ethos Agent Dev"), ("beta", "Ethos Agent Beta")):
    file = ROOT / f"app/src/{variant}/res/values/strings.xml"
    text = file.read_text()
    text, count = re.subn(r'(<string name="app_name">)[^<]+', rf'\g<1>{label}', text)
    assert count == 1
    file.write_text(text.replace("AntiGem", "Ethos Agent").replace(">AntiTerm<", ">Ethos Terminal<"))

# The i18n source: "AntiGem" is the product name in every text.
en = ROOT / "app/src/main/assets/i18n/en.json"
en.write_text(en.read_text().replace("AntiGem", "Ethos Agent"))
for json in (ROOT / "app/src/main/assets/i18n").glob("*.json"):
    if json.name == "en.json":
        continue
    json.write_text(json.read_text().replace("AntiGem", "Ethos Agent"))

# A separately signed fork cannot consume the upstream app's updates.
replace("app/src/main/java/ai/antigem/data/updater/AppUpdateManager.kt",
        'if (BuildConfig.DEBUG) return@withContext Result.failure(Exception("Update checks are off in debug builds."))',
        'if (BuildConfig.DEBUG || BuildConfig.APPLICATION_ID != "ai.antigem") '
        'return@withContext Result.failure(Exception("Install Ethos Agent updates from your build repository."))')
replace("app/src/main/java/ai/antigem/data/local/chroot/ChrootManager.kt",
        '"/data/local/antigem"', '"/data/local/ethos"')
for file in (ROOT / "scripts").glob("*.sh"):
    text = file.read_text()
    changed = text.replace("#!/data/data/ai.antigem/files/usr/bin/bash",
                           f"#!/data/data/{PACKAGE}/files/usr/bin/bash")
    if changed != text:
        file.write_text(changed)

(ROOT / "ETHOS-BUILD.md").write_text(
    "# Ethos Agent 2.0.9\n\nDerived from AntiGem v2.0.9 (GPL-3.0-or-later).\n"
    "Original copyright: Santosh Kurmi. Original LICENSE is preserved.\n"
    "Changes: Ethos Agent name and artwork, application ID app.ethos1, Termux shim names, "
    "am caller package, local ports, separate chroot directory, private signing key, manual app "
    "updates, and one user-written system prompt for OpenCode, Hermes Agent and DeepSeek Harness "
    "(the other agents are not offered). Netcap is bundled.\n"
    "Full-environment bootstrap users may need `pkg reinstall termux-tools`, as documented upstream.\n"
    "Build with Java 21, the pinned Gradle wrapper, Android SDK and Go from go.mod.\n"
    "Set AGENTX_KEYSTORE_PASSWORD and supply app/release.jks with alias agentx.\n"
    "Command: ./gradlew :app:assembleRelease -Pnetcap=bundle "
    "-Pkotlin.compiler.execution.strategy=in-process --max-workers=2\n")
print(f"Ethos Agent customization applied: {PACKAGE} ({len(PACKAGE)} characters)")

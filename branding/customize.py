#!/usr/bin/env python3
"""Apply the AgentX branding to the pinned, GPL-licensed AntiGem source."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1]).resolve()
PACKAGE = "my.gemapp1"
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
    replace(build, f'{setting} = "123456"', f'{setting} = System.getenv("AGENTX_KEYSTORE_PASSWORD")')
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

for variant, label in (("main", "AgentX"), ("debug", "AgentX Dev"), ("beta", "AgentX Beta")):
    file = ROOT / f"app/src/{variant}/res/values/strings.xml"
    text = file.read_text()
    text, count = re.subn(r'(<string name="app_name">)[^<]+', rf'\g<1>{label}', text)
    assert count == 1
    file.write_text(text.replace("AntiGem", "AgentX").replace(">AntiTerm<", ">AgentX Terminal<"))

# A separately signed fork cannot consume the upstream app's updates.
replace("app/src/main/java/ai/antigem/data/updater/AppUpdateManager.kt",
        'if (BuildConfig.DEBUG) return@withContext Result.failure(Exception("Update checks are off in debug builds."))',
        'if (BuildConfig.DEBUG || BuildConfig.APPLICATION_ID != "ai.antigem") '
        'return@withContext Result.failure(Exception("Install AgentX updates from your build repository."))')
replace("app/src/main/java/ai/antigem/data/local/chroot/ChrootManager.kt",
        '"/data/local/antigem"', '"/data/local/agentx"')
for file in (ROOT / "scripts").glob("*.sh"):
    text = file.read_text()
    changed = text.replace("#!/data/data/ai.antigem/files/usr/bin/bash",
                           f"#!/data/data/{PACKAGE}/files/usr/bin/bash")
    if changed != text:
        file.write_text(changed)

(ROOT / "AGENTX-BUILD.md").write_text(
    "# AgentX 2.0.9\n\nDerived from AntiGem v2.0.9 (GPL-3.0-or-later).\n"
    "Original copyright: Santosh Kurmi. Original LICENSE is preserved.\n"
    "Changes: launcher name and artwork, application ID my.gemapp1, Termux shim names, "
    "am caller package, local ports, separate chroot directory, private signing key and "
    "manual app updates. Netcap is bundled.\n"
    "Full-environment bootstrap users may need `pkg reinstall termux-tools`, as documented upstream.\n"
    "Build with Java 21, the pinned Gradle wrapper, Android SDK and Go from go.mod.\n"
    "Set AGENTX_KEYSTORE_PASSWORD and supply app/release.jks with alias agentx.\n"
    "Command: ./gradlew :app:assembleRelease -Pnetcap=bundle "
    "-Pkotlin.compiler.execution.strategy=in-process --max-workers=2\n")
print(f"AgentX customization applied: {PACKAGE} ({len(PACKAGE)} characters)")

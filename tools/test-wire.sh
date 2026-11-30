#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
javac --release 8 -d "$tmp" shared/src/main/java/cz/orbitos/shared/{Link,Frame,PairingPin}.java tests/java/FrameTest.java tests/java/PairingPinTest.java
java -cp "$tmp" FrameTest

java -cp "$tmp" PairingPinTest

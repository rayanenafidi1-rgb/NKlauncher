#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
PKG="$ROOT/build/naklauncher"
VERSION="2.9.0"

rm -rf "$PKG"
mkdir -p "$PKG/DEBIAN" "$PKG/opt/naklauncher/src" \
  "$PKG/opt/naklauncher/assets" "$PKG/usr/share/applications" \
  "$PKG/usr/share/icons/hicolor/256x256/apps" "$ROOT/dist"

echo "Bundling launcher dependencies..."
"$ROOT/venv/bin/python" -m pip install --disable-pip-version-check \
  --target "$PKG/opt/naklauncher/vendor" "minecraft-launcher-lib==8.0"

cp "$ROOT/src/main.py" "$ROOT/src/modpack.py" "$PKG/opt/naklauncher/src/"
cp "$ROOT/assets/icon.png" "$PKG/opt/naklauncher/assets/"
cp "$ROOT/assets/icon.png" "$PKG/usr/share/icons/hicolor/256x256/apps/naklauncher.png"

cat > "$PKG/DEBIAN/control" <<EOF
Package: naklauncher
Version: $VERSION
Section: games
Priority: optional
Architecture: all
Depends: python3 (>= 3.10), python3-tk, openjdk-21-jre
Maintainer: NKLauncher
Description: NKLauncher Minecraft launcher
EOF

cat > "$PKG/opt/naklauncher/launch.sh" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /opt/naklauncher/src/main.py "$@"
EOF
chmod 755 "$PKG/opt/naklauncher/launch.sh"

cat > "$PKG/usr/share/applications/naklauncher.desktop" <<'EOF'
[Desktop Entry]
Name=NKLauncher
Comment=Minecraft Launcher
Exec=/opt/naklauncher/launch.sh
Icon=naklauncher
Terminal=false
Type=Application
Categories=Game;
EOF

dpkg-deb --build --root-owner-group "$PKG" "$ROOT/dist/NKLauncher_${VERSION}_all.deb"
echo "BUILD SUCCESS: dist/NKLauncher_${VERSION}_all.deb"

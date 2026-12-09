#!/usr/bin/env bash
# Пересобрать все диаграммы: PNG (uml/img, для SDD и GitHub) и векторные PDF (uml/pdf).
# Нужны Java 17+, Maven и Graphviz (диаграмма классов ЛР6); для PDF – Google Chrome или Chromium.
set -euo pipefail
cd "$(dirname "$0")"
VER=1.2024.8
JAR="$HOME/.m2/repository/net/sourceforge/plantuml/plantuml/$VER/plantuml-$VER.jar"
[ -f "$JAR" ] || mvn -q dependency:get -Dartifact=net.sourceforge.plantuml:plantuml:$VER
java -Djava.awt.headless=true -jar "$JAR" -charset UTF-8 -tpng -o ../img src/[a-z]*.puml
# диаграмма развёртывания: открытые наконечники «manifest» (PNG – из исправленного SVG)
TMPD=$(mktemp -d)
java -Djava.awt.headless=true -jar "$JAR" -charset UTF-8 -tsvg -o "$TMPD" src/dpl-*.puml
for svg in "$TMPD"/*.svg; do
  python3 open_arrows.py "$svg" >/dev/null
  magick -background white "$svg" -flatten "img/$(basename "$svg" .svg).png"
done
# диаграмма компонентов ЛР6 задана координатами (порты на частях и зависимости, как в примере задания)
python3 src/cmp-gameshelf.py "$TMPD/cmp-gameshelf.svg"
magick -density 200 -background white "$TMPD/cmp-gameshelf.svg" -flatten img/cmp-gameshelf.png
rm -rf "$TMPD"

CHROME=$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)
if [ -z "$CHROME" ]; then echo "Chrome не найден – PDF не обновлены"; exit 0; fi
TMP=$(mktemp -d)
java -Djava.awt.headless=true -jar "$JAR" -charset UTF-8 -Sdpi=96 -tsvg -o "$TMP" src/[a-z]*.puml
mkdir -p pdf
python3 open_arrows.py "$TMP"/dpl-*.svg >/dev/null
python3 src/cmp-gameshelf.py "$TMP/cmp-gameshelf.svg"
for svg in "$TMP"/*.svg; do
  name=$(basename "$svg" .svg)
  w=$(grep -o 'width="[0-9.]*px"' "$svg" | head -1 | grep -o '[0-9.]*')
  h=$(grep -o 'height="[0-9.]*px"' "$svg" | head -1 | grep -o '[0-9.]*')
  case "$name" in
    cls-*|cmp-*|dpl-*)  # статические диаграммы ЛР6 – лист A4 альбомный, как в примерах задания
      printf '<!doctype html><meta charset="utf-8"><style>@page{size:A4 landscape;margin:10mm}html,body{margin:0;height:190mm}body{display:flex;align-items:center;justify-content:center}img{width:277mm;height:190mm;object-fit:contain}</style><img src="%s">' \
        "$name.svg" > "$TMP/$name.html" ;;
    *)
      printf '<!doctype html><meta charset="utf-8"><style>@page{size:%spx %spx;margin:0}html,body{margin:0}img{display:block}</style><img src="%s">' \
        "$w" "$h" "$name.svg" > "$TMP/$name.html" ;;
  esac
  "$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$PWD/pdf/$name.pdf" "file://$TMP/$name.html" 2>/dev/null
done
rm -rf "$TMP"
echo "PNG: img/, PDF: pdf/"

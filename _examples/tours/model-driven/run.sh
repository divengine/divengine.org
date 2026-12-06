#!/usr/bin/env bash
# The real runs shown on projects/ecosystem/model-driven/: divide's example generator, at divide v0.12.0,
# run with Runner's own command line, without divide. Writes out/: the generator's files the page quotes,
# what each run printed, and the reports and class it wrote. Needs php, composer, curl and tar.
#
#     bash _examples/tours/model-driven/run.sh
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tag=v0.12.0
work=$(mktemp -d "$here/.work.XXXXXX")
trap 'rm -rf "$work"' EXIT
curl -sSL "https://codeload.github.com/divengine/divide/tar.gz/refs/tags/$tag" \
  | tar -xz -C "$work" --strip-components=3 "divide-${tag#v}/examples/generator"
cd "$work"
COMPOSER_HOME="$work/.composer" composer install -q --no-interaction --no-progress
out="$here/out"
mkdir -p "$out"
cp model/package_info.json "$out/model.json"
cp templates/dto.tpl "$out/dto.tpl"
cp flows/generate_php_dto.yml "$out/flow.yml"
run() { php vendor/divengine/runner/bin/run.php flows/generate_php_dto.yml --context generate.json --root functions; }
run > "$out/run1.txt"
cp build/report.json "$out/report1.json"
cp build/src/PackageInfo.php "$out/PackageInfo.php"
run > "$out/run2.txt"
cp build/report.json "$out/report2.json"
# A model with a wrong type and a field twice: validation ends the run before anything is written.
php -r '$p="model/package_info.json"; $m=json_decode(file_get_contents($p), true);
  $m["fields"][3]["type"]="integer"; $m["fields"][]=$m["fields"][0];
  file_put_contents($p, json_encode($m, JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES));'
set +e
run > "$out/broken.txt" 2>&1
echo "exit code $?" >> "$out/broken.txt"
set -e
php -r '$i=json_decode(file_get_contents("vendor/composer/installed.json"), true);
  foreach ($i["packages"] as $p) echo $p["name"], " ", ltrim($p["version"], "v"), "\n";
  echo "php ", PHP_MAJOR_VERSION, ".", PHP_MINOR_VERSION, "\n";' > "$out/versions.txt"
echo "divide $tag examples/generator: $(tr '\n' ' ' < "$out/versions.txt")"

<?php
// Renders every Div example of projects/div/ with the real Div engine, into out/.
// Uses the Div version that composer.json pins (composer install, in this folder). See README.md.
require $argv[1] ?? __DIR__ . '/vendor/autoload.php';

use divengine\div;

$here = __DIR__;
chdir("$here/templates");  // so that @_DIALECT and {% includes %} resolve next to the templates
@mkdir("$here/out");

$model = json_decode(file_get_contents("$here/model.json"), true);
$cases = [
    // One model, many outputs
    'php' => $model, 'sql' => $model, 'ts' => $model, 'md' => $model, 'html' => $model,
    // Dialects: the same output from Div's syntax and from a Twig-like dialect
    'canon' => ['name' => 'Ada', 'items' => ['models', 'templates', 'code']],
    'twig' => ['name' => 'Ada', 'items' => ['models', 'templates', 'code']],
    'ignore' => ['name' => 'Product'],
    // Mechanisms
    'capsule' => ['product' => ['name' => 'Banana', 'price' => 20.5]],
    'cond' => ['stock' => 3],
    'cond0:cond' => ['stock' => 0],
    'formula' => ['price' => 2.5, 'qty' => 3],
    'include' => ['title' => 'Shop', 'text' => 'Fresh today.'],
];

foreach ($cases as $key => $data) {
    [$out, $tpl] = array_pad(explode(':', $key), 2, null);
    $tpl ??= $out;
    file_put_contents("$here/out/$out.txt", (string) new div("$here/templates/$tpl.tpl", $data));
    echo "$out\n";
}
// The quick start, run as a reader runs it: php render.php in its folder, with Div in vendor/.
$quick = "$here/quickstart";
if (!file_exists("$quick/vendor")) {
    symlink(dirname((new ReflectionClass(div::class))->getFileName(), 4), "$quick/vendor");
}
$php = escapeshellarg(PHP_BINARY);
exec("cd " . escapeshellarg($quick) . " && $php render.php 2>&1", $lines, $status);
if ($status !== 0) {
    fwrite(STDERR, implode("\n", $lines) . "\n");
    exit(1);
}
file_put_contents("$here/out/quickstart.txt", shell_exec("cd " . escapeshellarg($quick) . " && $php render.php"));
echo "quickstart\n";

$version = (new ReflectionClass(div::class))->getStaticPropertyValue('__version');
file_put_contents("$here/out/version.txt", "$version\n");
echo "Div $version\n";

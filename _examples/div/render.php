<?php
// Renders every Div example of projects/div/ with the real Div engine, into out/.
// php _examples/div/render.php PATH/TO/vendor/autoload.php   (a project with divengine/div installed)
require $argv[1];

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
    // Until nothing changes: the first pass (the list it points to is unknown), then the result
    'meta-pass1:meta' => ['list' => 'fruits'],
    'meta' => ['list' => 'fruits', 'fruits' => ['apple', 'pear', 'plum']],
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
echo 'Div ', (new ReflectionClass(div::class))->getStaticPropertyValue('__version'), "\n";

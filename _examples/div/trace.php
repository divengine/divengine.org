<?php
// Records how the real Div engine rewrote templates/meta.tpl, pass by pass, into out/meta-trace.json.
// Div is not changed: a subclass receives the notes of Div's log mode (div::logOn()) and keeps
// the template's source each time it changed. Only the main engine counts: Div also starts
// helper engines (one for each item of a list), whose notes are left out.
//     php _examples/div/trace.php   (see README.md)
require $argv[1] ?? __DIR__ . '/vendor/autoload.php';

use divengine\div;

class traced extends div
{
    public static array $states = [];
    public static ?int $main = null;

    public function logger($msg, $level = 'INFO')
    {
        self::$main ??= spl_object_id($this);
        if (spl_object_id($this) !== self::$main) {
            return;
        }
        $src = (string) $this->__src;
        $last = end(self::$states);
        // While Div resolves a loop's name it sets the loop's body aside behind a unique
        // marker that changes on every run: that internal step is not kept.
        if (str_starts_with((string) $msg, 'Parsing match:')) {
            return;
        }
        if ($src !== '' && ($last === false || $last['src'] !== $src)) {
            self::$states[] = ['message' => (string) $msg, 'src' => $src];
        }
    }
}

$here = __DIR__;
chdir("$here/templates");
div::logOn(stripos(PHP_OS_FAMILY, 'win') === 0 ? 'NUL' : '/dev/null');
$out = (string) new traced("$here/templates/meta.tpl", ['list' => 'fruits', 'fruits' => ['apple', 'pear', 'plum']]);
file_put_contents("$here/out/meta-trace.json", json_encode(['states' => traced::$states, 'output' => $out], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES) . "\n");
foreach (traced::$states as $i => $s) {
    echo "--- state $i ({$s['message']})\n{$s['src']}\n";
}
echo "--- output\n$out";

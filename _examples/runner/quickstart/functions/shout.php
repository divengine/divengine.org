<?php
return fn (array &$context): string =>
    strtoupper($context["greeting"]) . "!";

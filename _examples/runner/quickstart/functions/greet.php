<?php
return fn (array &$context): string =>
    "Hello " . $context["name"];

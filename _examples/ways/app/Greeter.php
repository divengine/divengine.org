<?php

#id = greeter
#listen = /greeter

class Greeter
{
    // The way in #listen runs Run()
    public static function Run()
    {
        echo "Greeter::Run()\n";
    }

    #listen@Bye = /greeter/bye
    public static function Bye()
    {
        echo "Greeter::Bye()\n";
    }
}

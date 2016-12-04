
from parser import parse


raw = (
    """
    {

        @Y      [ -> [ f ]  : [ f f @ ] ]

        @dup    [ -> [ x ]  : x x ]
        @drop   [ -> [ x ]  : ]

        @swap   [ -> [ x y ]  : y x ]
        @over   [ -> [ x y ]  : x y x ]
        @dupd   [ -> [ x y ]  : x x y ]
        @dropd  [ -> [ x y ]  : y ]
        @nip    [ -> [ x y ]  : y ]
        @tuck   [ -> [ x y ]  : y x y ]
        @2dup   [ -> [ x y ]  : x y x y ]

        @swapd  [ -> [ x y z ]  : y x z ]
        @rot    [ -> [ x y z ]  : y z x ]
        @unrot  [ -> [ x y z ]  : z x y ]

        @head   [ .. @pop   -> [ h t ]  : h ]
        @tail   [ .. @pop   -> [ h t ]  : t ]
        @cons   [ .. @push  : ]

        @fold   [ -> [ .. xs f ]  [] [ .. xs @head f @  .. xs @tail f @fold ] xs @nil ?? ]
        @map    [ -> [ xs f ]  [ [] ] [ : xs @head f @  : xs @tail f @map  .. @push ] xs @nil ?? ]

        @dip    [ -> [ .. x f ]   .. f @  : x ]
        @keep   [ -> [ x f ]     : x f @  : x ]
        @bi     [ -> [ x f g ]   : x f @  : x g @ ]
        @cleave [ -> [ x fs ]  [] [ : x fs @head @  : x fs @tail @cleave  .. @push ] fs @nil ?? ]
        @cleave [ -> [ x fs ]  [] [ : x fs @head @  : x fs @tail @cleave           ] fs @nil ?? ]

    }
    """
)

stdlib = parse(raw)[0]

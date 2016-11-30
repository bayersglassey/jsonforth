
lib = {
    '@dup':
        ['=', ['x'], 'x', 'x'],
    '@drop':
        ['=', ['x']],
    '@swap':
        ['=', ['x', 'y'], 'y', 'x'],
    '@over':
        ['=', ['x', 'y'], 'x', 'y', 'x'],
    '@dupd':
        ['=', ['x', 'y'], 'x', 'x', 'y'],
    '@dropd':
        ['=', ['x', 'y'], 'y'],
    '@nip':
        ['=', ['x', 'y'], 'y'],
    '@tuck':
        ['=', ['x', 'y'], 'y', 'x', 'y'],
    '@swapd':
        ['=', ['x', 'y', 'z'], 'y', 'x', 'z'],
    '@rot':
        ['=', ['x', 'y', 'z'], 'y', 'z', 'x'],
    '@unrot':
        ['=', ['x', 'y', 'z'], 'z', 'x', 'y'],
    '@2dup':
        ['=', ['x', 'y'], 'x', 'y', 'x', 'y'],

    '@dip':
        ['=', ['x', 'f'], 'f', '@', 'x'],
    '@keep':
        ['=', ['x', 'f'], 'x', 'f', '@', 'x'],
    '@bi':
        ['=', ['x', 'f', 'g'], 'x', 'f', '@', 'x', 'g', '@'],
    '@cleave':
        ['=', ['x', 'fs'], [], ['x', 'fs', '@head', '@', 'x', 'fs', '@tail', '@cleave'], 'fs', '@isnil', '??'],
    '@@cleave':
        ['=', ['x', 'fs', 'cleave'], [], ['x', 'fs', '@head', '@', 'x', 'fs', '@tail', 'cleave', '@@'], 'fs', '@isnil', '??'],

    '@fold':
        ['=', ['x', 'xs', 'f'], ['x'], ['x', 'xs', '@head', 'f', '@', 'xs', '@tail', 'f', '@fold'], 'xs', '@isnil', '??'],
    '@fold':
        ['=', ['xs', 'f'], [], ['xs', '@head', 'f', '@', 'xs', '@tail', 'f', '@fold'], 'xs', '@isnil', '??'],
    '@map':
        ['=', ['xs', 'f'], [[]], ['xs', '@head', 'f', '@', 'xs', '@tail', 'f', '@map', '@cons'], 'xs', '@isnil', '??'],

    '@cleave': [
        '=', ['x', 'fs'],

        [],
        [
            'x', 'fs', '@head', '@',
            'x', 'fs', '@tail', '@cleave'
        ],
        'fs', '@isnil', '??'
    ],

    """
    Let's write a parser!
    And use it in the REPL!

    := {
        @dup : [= [x] x x]
        @drop : [= [x]]
        @swap : [= [x y] y x]
        @over : [= [x y] x y x]
        @cleave : [
            = [x fs]

            []
            [
                x fs @head @
                x fs @tail @cleave
            ]
            fs @isnil ??
        ]
    }

    """
}

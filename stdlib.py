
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
        ['=', ['x', 'A'], 'A', '@', 'x'],
    '@keep':
        ['=', ['x', 'A'], 'x', 'A', '@', 'x'],
    '@bi':
        ['=', ['x', 'A', 'B'], 'x', 'A', '@', 'x', 'B', '@'],
    '@cleave':
        ['=', ['x', 'As'], [], ['x', 'As', '@head', '@', 'x', 'As', '@tail', '@cleave'], 'As', '@isnil', '?'],
    '@@cleave':
        ['=', ['x', 'As', 'cleave'], [], ['x', 'As', '@head', '@', 'x', 'As', '@tail', 'cleave', '@@'], 'As', '@isnil', '?'],

    '@rec':
        ['=', ['xs', 'A'], [], ['xs', '@head', 'A', '@', 'xs', '@tail', 'A', '@fold'], 'xs', '@isnil', '?'],
    '@fold':
        ['=', ['x', 'xs', 'A'], ['x'], ['x', 'xs', '@head', 'A', '@', 'xs', '@tail', 'A', '@fold'], 'xs', '@isnil', '?'],
    '@fold':
        ['=', ['xs', 'A'], [], ['xs', '@head', 'A', '@', 'xs', '@tail', 'A', '@fold'], 'xs', '@isnil', '?'],
    '@map':
        ['=', ['xs', 'A'], [[]], ['xs', '@head', 'A', '@', 'xs', '@tail', 'A', '@map', '@cons'], 'xs', '@isnil', '?'],

    '@cleave':
        ['=', ['x', 'As'], [], ['x', 'As', '@head', '@', 'x', 'As', '@tail', '@cleave'], 'As', '@isnil', '?'],
}

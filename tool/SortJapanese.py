from Npp import editor

def kana_key(text):
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'ignore')
    return u''.join(
        unichr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c
        for c in text
    )

lines = editor.getText().splitlines()
lines.sort(key=kana_key)

eol = '\r\n' if editor.getEOLMode() == 0 else '\n'
editor.setText(eol.join(lines))

import re
from Npp import editor, notepad

# Configuration: number of header and footer lines to skip
HEADER_LINES = 7
FOOTER_LINES = 0

def kana_key(text):
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'ignore')
    # Strip leading numbering (e.g. "1.") and ALL types of spaces (half-width, full-width, NBSP)
    clean_text = re.sub(r'^[\s\u3000\xa0]*\d+\.[\s\u3000\xa0]*', u'', text)
    # Convert Katakana to Hiragana for comparison
    return u''.join(
        unichr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c
        for c in clean_text
    )

eol = '\r\n' if editor.getEOLMode() == 0 else '\n'
lines = editor.getText().splitlines()
total = len(lines)

if total > HEADER_LINES + FOOTER_LINES:
    header = lines[:HEADER_LINES]
    body_end = total - FOOTER_LINES if FOOTER_LINES > 0 else total
    body = lines[HEADER_LINES:body_end]
    footer = lines[body_end:] if FOOTER_LINES > 0 else []

    body.sort(key=kana_key)

    if footer:
        result = eol.join(header + body) + eol + eol + eol.join(footer)
    else:
        result = eol.join(header + body) + eol

    editor.setText(result)
    notepad.save()

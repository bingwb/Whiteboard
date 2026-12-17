import re
from Npp import editor, notepad

def kana_key(text):
    if isinstance(text, bytes):
        text = text.decode('utf-8', 'ignore')
    # Strip leading numbering (e.g. "1.") and ALL types of spaces
    clean_text = re.sub(r'^[\s\u3000\xa0]*\d+\.[\s\u3000\xa0]*', u'', text)
    # Convert Katakana to Hiragana for comparison
    return u''.join(
        unichr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c
        for c in clean_text
    )

raw_input = notepad.prompt(
    "Header lines, Footer lines (e.g. 7, 0):",
    "Sort Japanese Settings",
    "7, 0"
)

if raw_input is not None:
    u_input = raw_input.decode('utf-8', 'ignore').strip()
    parts = [p for p in re.split(ur'[,\uff0c\s]+', u_input) if p]

    try:
        header_lines = int(parts[0]) if len(parts) >= 1 else 7
        footer_lines = int(parts[1]) if len(parts) >= 2 else 0
    except ValueError:
        notepad.messageBox("Invalid input. Please enter numbers like: 7, 0", "Sort Japanese")
        header_lines = -1

    if header_lines >= 0 and footer_lines >= 0:
        eol = '\r\n' if editor.getEOLMode() == 0 else '\n'
        lines = editor.getText().splitlines()
        total = len(lines)

        if total > header_lines + footer_lines:
            header = lines[:header_lines]
            body_end = total - footer_lines if footer_lines > 0 else total
            body = lines[header_lines:body_end]
            footer = lines[body_end:] if footer_lines > 0 else []

            body.sort(key=kana_key)

            if footer:
                result = eol.join(header + body) + eol + eol + eol.join(footer)
            else:
                result = eol.join(header + body) + eol

            editor.setText(result)
            notepad.save()

            # Move cursor to the very end of the document and ensure editor focus
            editor.documentEnd()
            editor.grabFocus()

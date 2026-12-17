# Notepad++日语单词排序

1. **安装插件：** 点击 Notepad++ 顶部菜单 插件 -> 插件管理，搜索并安装 PythonScript（安装后需重启 Notepad++）。
2. **新建脚本： **点击 插件 -> PythonScript -> New Script，命名为 SortJapanese.py 并保存。
3. **粘贴以下代码：**

```py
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
```

Scripts 菜单没有刷新（需要重启 Notepad++），或者脚本没有保存在 PythonScript 默认识别的脚本目录下。
在 Notepad++ 中，新创建的脚本不会立刻动态出现在菜单列表里。请按以下步骤排查并解决：

1. 检查保存路径（最常见原因）

当你点击 New Script 时，如果手动切换了保存文件夹，PythonScript 就不会在菜单中显示它。请确保 SortJapanese.py 位于以下两个默认目录之一：
• 用户脚本目录（推荐）： %AppData%\Notepad++\plugins\config\PythonScript\scripts\
(你可以直接在 Windows 文件资源管理器地址栏粘贴上述路径并回车打开)
• 全局脚本目录： Notepad++安装目录\plugins\PythonScript\scripts\ `C:\Program Files\Notepad++\plugins\PythonScript\scripts`

2. 重启 Notepad++ 刷新菜单

• 将 SortJapanese.py 放入上述正确的 scripts 文件夹后，完全关闭并重新打开 Notepad++，再次点击 插件 -> PythonScript -> Scripts，即可看到 SortJapanese。

3. 备选方案：直接在控制台运行（无需找菜单）

如果急着排序，或者不想重启，可以直接通过 PythonScript 控制台执行：
1. 点击顶部菜单 插件 -> PythonScript -> Show Console（底部会弹出控制台）。
2. 在底部输入栏中粘贴以下单行命令并按回车（Enter）：

python

```py
import locale; locale.setlocale(locale.LC_COLLATE, 'Japanese_Japan.932'); lines = editor.getText().splitlines(); lines.sort(key=locale.strxfrm); editor.setText('\r\n'.join(lines))
```

执行后如果控制台报错（例如提示 unsupported locale setting），或者你希望只对选中的部分行进行排序而不是全文排序，把报错信息或需求告诉我，我帮你调整代码。

太好了，问题顺利解决了！
现在只要你需要不区分平片假名对日语文本进行五十音排序，直接在 Notepad++ 菜单里点击 插件 -> PythonScript -> Scripts -> SortJapanese 就能一键搞定。

如果你平时高频使用这个功能，还可以顺手给它绑定一个快捷键（在 插件 -> PythonScript -> Configuration 里把 SortJapanese 添加到 Menu items，重启后就能在 设置 -> 管理快捷键 的 Plugin commands 里给它设置组合键了）。

后续如果你需要为这个脚本追加快捷键绑定，或者想扩展忽略空行、倒序排列、按特定分隔符后的假名排序等功能，随时告诉我！


改进后的版本：

```py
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
```

---

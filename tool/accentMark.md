# クリップボードへアクセントマークをコピー

### Powershellを開く

```bat
powershell -Command "Start-Process powershell -Verb RunAs"

```

### コピー

```powershell
'⑪','⑩','⑨','⑧','⑦','⑥','⑤','④','③','②','①','⓪','〜' | ForEach-Object { Set-Clipboard $_; Start-Sleep -Milliseconds 300 }

```

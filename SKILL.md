---
name: xlsx-to-sheets-typer
description: Lee un .xlsx y lo "tipea" automáticamente en la app que esté al frente (Google Sheets en Chrome, Excel Online, Notion tables, Airtable, etc.) simulando teclado del usuario. Útil cuando no podés usar APIs (cuenta sin acceso programático, demo en vivo, etc.) pero querés migrar datos rápido sin escribirlos a mano. Cross-platform (macOS / Linux / Windows).
triggers:
  - "pasa este excel a google sheets"
  - "tipea esta hoja en otra app"
  - "migra datos sin API"
  - "mueve registros simulando teclado"
  - "convierte xlsx en una hoja online"
---

# xlsx-to-sheets-typer

## Cuándo invocar esta skill

Cuando el usuario quiere mover datos de un **archivo .xlsx local** a una **aplicación de hoja de cálculo en el navegador (o cualquier app con campos editables)** y NO puede o no quiere usar API. Casos típicos:

- "Pasa esto a Google Sheets que tengo abierto"
- "Mete estos datos en Airtable / Notion / Excel Online"
- "Tipea uno por uno los registros para que se vea cómo se está cargando"
- Demo en vivo donde se requiere ver la inserción manual

## Cómo usar

```bash
python3 ~/.claude/skills/xlsx-to-sheets-typer/scripts/type_xlsx.py \
  /path/to/file.xlsx \
  --target chrome \
  --delay 1.0
```

### Argumentos clave

- `--target`: nombre de la app a enfocar antes de tipear. Opciones comunes: `chrome`, `safari`, `firefox`, `arc`, `excel`, `numbers`. En Linux/Windows usa el título de ventana.
- `--sheet`: nombre o índice de la hoja del xlsx a leer (default: la primera).
- `--start-row` / `--end-row`: rango de filas a tipear (1-indexed). Default: todas.
- `--start-col` / `--end-col`: rango de columnas. Default: todas.
- `--delay`: segundos entre filas. Default 0.5. Usa `1.0+` si quieres ver el proceso "uno por uno" en vivo.
- `--no-header`: omite la primera fila (cuando el destino ya tiene headers).
- `--dry-run`: imprime lo que tipearía sin tocar el teclado, útil para previsualizar.
- `--start-cell`: tipo "A1" — si quieres usar el Name Box / Go-To al inicio para asegurar la celda destino. Solo en Google Sheets.

### Ejemplos

```bash
# Migrar todo el archivo a Google Sheets que esté abierto en Chrome
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx --target chrome

# Solo filas 2-11 (sin header) con delay visible
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx \
  --target chrome --start-row 2 --delay 1.5

# Preview sin tipear nada
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx --dry-run
```

## Pre-requisitos

- Python 3.10+
- `pip install openpyxl`
- **macOS**: usa AppleScript nativo (no requiere instalación extra). Necesita permiso de Accesibilidad para Terminal.app (System Settings → Privacy & Security → Accessibility).
- **Linux**: requiere `xdotool` (`sudo apt install xdotool` o equivalente).
- **Windows**: `pip install pywinauto` (alternativamente `pyautogui`).

## Flujo recomendado

1. **Abrir el destino** (Google Sheets en Chrome, Airtable, etc.) y posicionar el cursor en la celda inicial (A1 normalmente).
2. **Volver a Terminal** sin tocar nada más.
3. **Ejecutar el comando** — el script activa la app destino y empieza a tipear.
4. **Quitar las manos del teclado** durante la ejecución (cualquier tecla rompe el flujo).

## Notas y limitaciones

- Detección visual: el script NO valida que el cursor esté en A1 antes de empezar. Si querés esa garantía, usa `--start-cell A1` (solo Google Sheets, abre el Name Box con `Cmd+J` o equivalente). Si la celda activa es otra, los datos caen ahí.
- Velocidad: macOS osascript es ~5 keystrokes/segundo por celda. Para hojas grandes (>500 filas) considera dividir en chunks.
- Fórmulas: el script tipea valores como texto. Si una celda en el xlsx contiene `=A1+B1`, el destino la interpretará como fórmula nueva, no como la fórmula original del xlsx.
- Caracteres especiales: emoji y caracteres no-ASCII funcionan en macOS/Linux. En Windows con pywinauto algunos caracteres acentuados pueden requerir clipboard fallback.

## Por qué no usar APIs directamente

Existen `gspread`, `pygsheets`, etc. para Google Sheets vía OAuth. Esta skill es complementaria — útil cuando:

- No tenés credenciales del workspace destino (cliente, prospect, demo).
- Querés que el proceso sea **visual** y se note humano (demos, screencast).
- El destino no es Google (Airtable, Notion, Coda) y la API es lenta o paga.

Si sí tenés API key, usá la API. Esta skill es para los casos donde no.

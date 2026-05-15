# xlsx-to-sheets-typer

> Lee un `.xlsx` local y lo tipea automáticamente en cualquier app que esté al frente (Google Sheets, Airtable, Notion, Excel Online, etc.) simulando el teclado del usuario. Cross-platform (macOS / Linux / Windows). Cero APIs, cero credenciales.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Skill for Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://claude.com/claude-code)

## ¿Para qué sirve?

Cuando necesitás migrar datos de un Excel local a una hoja de cálculo en el navegador (o cualquier app con campos editables) **sin acceso a la API** del destino:

- Cliente abrió su Google Workspace, no podés añadir un service account.
- Demo en vivo donde la audiencia necesita ver cómo se cargan los registros.
- Destino sin API decente (Notion tables, Coda).
- Hojas con fórmulas o formato que la API destruiría.

Esta skill tipea los datos como lo haría un humano — pero a 10 filas/segundo y sin equivocarse.

## Demo

```bash
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx --target chrome --delay 1.0
```

Tenés Google Sheets abierto en Chrome con A1 seleccionada. Le das Enter al comando, ves cómo cada celda se llena sola con el delay configurado.

## Instalación

### Opción 1 — Como skill de Claude Code

```bash
# Clonar el repo a tu carpeta de skills-source
git clone https://github.com/xgael/xlsx-to-sheets-typer.git \
  ~/.claude/skills-source/xlsx-to-sheets-typer

# Crear symlink en skills/
ln -s ~/.claude/skills-source/xlsx-to-sheets-typer \
  ~/.claude/skills/xlsx-to-sheets-typer

# Instalar dependencias Python
pip3 install openpyxl
```

Después en Claude Code podés decir `/xlsx-to-sheets-typer` o simplemente pedir cosas como "pasa este excel a google sheets que tengo abierto" y la skill se activa sola.

### Opción 2 — Como script standalone

```bash
git clone https://github.com/xgael/xlsx-to-sheets-typer.git
cd xlsx-to-sheets-typer
pip3 install openpyxl
python3 scripts/type_xlsx.py --help
```

## Pre-requisitos por OS

| OS | Requiere |
|---|---|
| macOS 11+ | Nada extra. AppleScript es nativo. Permiso de **Accesibilidad** para Terminal/iTerm (System Settings → Privacy & Security → Accessibility) |
| Linux | `sudo apt install xdotool` (o equivalente en tu distro) |
| Windows | `pip install pyautogui pywinauto` |

## Uso

```bash
python3 scripts/type_xlsx.py FILE.xlsx [opciones]
```

### Opciones

| Flag | Default | Descripción |
|---|---|---|
| `--target` | `chrome` | App a enfocar antes de tipear. En macOS acepta alias (`chrome`/`safari`/`excel`/`numbers`) o el nombre completo de la app. |
| `--sheet` | primera | Nombre o índice 0-based de la hoja del xlsx. |
| `--start-row` | `1` | Primera fila a leer (1-indexed). |
| `--end-row` | última | Última fila inclusive. |
| `--start-col` | `1` | Primera columna. |
| `--end-col` | última | Última columna. |
| `--delay` | `0.5` | Segundos entre filas. Subí a `1.0+` para demos visuales. |
| `--no-header` | off | Omite la primera fila del rango (cuando el destino ya tiene headers). |
| `--start-cell` | `none` | Antes de tipear, ir a esta celda (ej: `A1`). Solo Google Sheets. |
| `--dry-run` | off | Imprime lo que tipearía sin tocar el teclado. Útil para previsualizar. |

### Ejemplos

```bash
# Migrar todo a Google Sheets en Chrome
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx --target chrome

# Solo filas 2-11 (sin header) con delay visible
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx \
  --target chrome --start-row 2 --delay 1.5

# Preview sin tipear nada
python3 scripts/type_xlsx.py ~/Desktop/inventario.xlsx --dry-run

# Hoja específica del workbook + ir a A1 antes
python3 scripts/type_xlsx.py ~/data.xlsx \
  --sheet "Inventario" --start-cell A1 --target arc
```

## Flujo recomendado

1. **Abrir el destino** (Google Sheets en Chrome, Airtable, etc.).
2. **Posicionar el cursor en la celda inicial** (A1 normalmente).
3. **Volver a Terminal** sin tocar nada más en el destino.
4. **Ejecutar el comando**.
5. **Quitar las manos del teclado** durante la ejecución.

## Cómo trata cada tipo de dato

| Tipo en xlsx | Cómo se tipea |
|---|---|
| Texto | Tal cual |
| Entero | `1234` (sin formato) |
| Float | `1234.56` (sin notación científica, hasta 6 decimales) |
| Bool | `TRUE` / `FALSE` |
| Fecha | `dd/mm/yyyy` |
| DateTime | `dd/mm/yyyy HH:MM` |
| Vacía | Saltada con un Tab |
| Fórmula `=A1+B1` | Se tipea como **texto** — el destino la re-interpretará como fórmula nueva si arranca con `=` |

## Limitaciones

- **No detecta visualmente** dónde está la celda activa. Si no asegurás A1 antes, los datos caen en cualquier celda que esté seleccionada.
- **Velocidad**: ~5 keystrokes/segundo en macOS por celda. Para hojas grandes (>1k filas) considerá dividir en chunks.
- **Caracteres especiales**: emoji y Unicode funcionan en macOS/Linux. Windows puede requerir fallback a clipboard para acentos en algunas apps.
- **Cualquier tecla del usuario durante la ejecución rompe el flujo** — sentate, alejate del teclado, mirá el café hacer su magia.

## Cuándo NO usar esta skill

- Si tenés OAuth de Google Workspace → usá `gspread` (API).
- Si el destino es Excel Online y tu org tiene Microsoft Graph → usá la API.
- Si son datos sensibles que NO deben pasar por el clipboard / keystroke layer → usá API.

Esta skill es para los casos donde **no podés** o **no querés** complicarte con auth.

## Caso de uso real

[Forbes México ERP](https://forbes-erp.vercel.app) tiene una pantalla de "carga rápida" donde los ejecutivos quieren mover datos legacy de Excel a Google Sheets compartidas con clientes externos. La cuenta del cliente no permite agregar un service account → la skill carga 300 filas en ~5 min sin tocar el teclado. Antes tardaba 2 días manuales.

## Licencia

MIT. Hacé fork, modificá, distribuí — solo mantené el copyright.

## Autor

[xgael](https://github.com/xgael) ([B Drive IT](https://b-drive.com.mx))

Si te sirvió, ⭐ el repo y compartilo. Si encontrás bugs, abrí un issue.

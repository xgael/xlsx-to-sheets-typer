#!/usr/bin/env python3
"""xlsx-to-sheets-typer — CLI principal.

Lee un .xlsx con openpyxl y tipea cada celda en la app que esté al frente,
usando teclado del usuario simulado (osascript en macOS, xdotool en Linux,
pywinauto en Windows).

Uso típico:

    python3 type_xlsx.py /path/to/file.xlsx --target chrome --delay 1.0

Ver README.md para todos los argumentos.
"""
from __future__ import annotations

import argparse
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterable


# ── Lectura del XLSX ─────────────────────────────────────────────────────────


def read_xlsx(
    path: Path,
    sheet: str | int | None = None,
    start_row: int = 1,
    end_row: int | None = None,
    start_col: int = 1,
    end_col: int | None = None,
    no_header: bool = False,
) -> list[list[str]]:
    """Devuelve filas (listas de strings) leídas del archivo y rango pedido."""
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError(
            "Falta openpyxl. Instalá con: pip install openpyxl"
        ) from exc

    wb = load_workbook(path, data_only=True, read_only=True)
    if sheet is None:
        ws = wb[wb.sheetnames[0]]
    elif isinstance(sheet, int):
        ws = wb[wb.sheetnames[sheet]]
    else:
        ws = wb[sheet]

    effective_start = start_row + 1 if no_header else start_row

    rows: list[list[str]] = []
    for row_idx, row in enumerate(
        ws.iter_rows(
            min_row=effective_start,
            max_row=end_row,
            min_col=start_col,
            max_col=end_col,
            values_only=True,
        ),
        start=effective_start,
    ):
        cells = [_format_value(v) for v in row]
        # Skip filas 100% vacías
        if all(c == "" for c in cells):
            continue
        rows.append(cells)
    return rows


def _format_value(value) -> str:
    """Convierte cualquier valor de celda a string apto para keystroke."""
    if value is None:
        return ""
    # datetime / date
    if hasattr(value, "strftime"):
        # Heurística: si tiene componente de hora ≠ 00:00:00, formato datetime
        if hasattr(value, "hour") and (value.hour or value.minute or value.second):
            return value.strftime("%d/%m/%Y %H:%M")
        return value.strftime("%d/%m/%Y")
    # bool antes que int (bool es subclase de int)
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    # número entero
    if isinstance(value, int):
        return str(value)
    # número float — sin notación científica, max 6 decimales
    if isinstance(value, float):
        formatted = f"{value:.6f}".rstrip("0").rstrip(".")
        return formatted if formatted else "0"
    return str(value)


# ── Inyectores de keystroke por OS ────────────────────────────────────────────


class KeystrokeInjector:
    """Interface base."""

    def focus_app(self, target: str) -> None:
        raise NotImplementedError

    def type_text(self, text: str) -> None:
        raise NotImplementedError

    def press_tab(self) -> None:
        raise NotImplementedError

    def press_enter(self) -> None:
        raise NotImplementedError

    def go_to_cell(self, cell: str) -> None:
        """Implementación opcional para apuntar a una celda específica."""
        pass


class MacOSInjector(KeystrokeInjector):
    """Backend de macOS — usa osascript + System Events."""

    APP_ALIASES = {
        "chrome": "Google Chrome",
        "safari": "Safari",
        "firefox": "Firefox",
        "brave": "Brave Browser",
        "arc": "Arc",
        "excel": "Microsoft Excel",
        "numbers": "Numbers",
        "edge": "Microsoft Edge",
    }

    def _run(self, script: str) -> None:
        subprocess.run(["osascript", "-e", script], check=True)

    def focus_app(self, target: str) -> None:
        app = self.APP_ALIASES.get(target.lower(), target)
        self._run(f'tell application "{app}" to activate')
        time.sleep(0.5)

    def type_text(self, text: str) -> None:
        if not text:
            return
        # Escapar comillas dobles y backslashes para AppleScript
        escaped = text.replace("\\", "\\\\").replace('"', '\\"')
        self._run(f'tell application "System Events" to keystroke "{escaped}"')

    def press_tab(self) -> None:
        self._run('tell application "System Events" to key code 48')

    def press_enter(self) -> None:
        self._run('tell application "System Events" to key code 36')

    def go_to_cell(self, cell: str) -> None:
        """Google Sheets: Cmd+J abre el Name Box donde se puede tipear A1."""
        # En realidad Cmd+J en Sheets es "Insert > Notes" en algunos teclados.
        # Lo más confiable es Cmd+↑ y Cmd+← para llegar a A1.
        # Para celdas arbitrarias, usar Name Box requiere shortcut específico.
        if cell.upper() == "A1":
            self._run(
                'tell application "System Events" to key code 126 using {command down}'
            )  # Cmd+↑
            time.sleep(0.15)
            self._run(
                'tell application "System Events" to key code 123 using {command down}'
            )  # Cmd+←
            time.sleep(0.15)
        # Otros: el usuario debe posicionar manualmente o usar atajo.


class LinuxInjector(KeystrokeInjector):
    """Backend de Linux — usa xdotool."""

    def _xdo(self, *args: str) -> None:
        subprocess.run(["xdotool", *args], check=True)

    def focus_app(self, target: str) -> None:
        # xdotool busca por nombre de ventana
        self._xdo("search", "--name", target, "windowactivate")
        time.sleep(0.5)

    def type_text(self, text: str) -> None:
        if not text:
            return
        self._xdo("type", "--delay", "20", text)

    def press_tab(self) -> None:
        self._xdo("key", "Tab")

    def press_enter(self) -> None:
        self._xdo("key", "Return")


class WindowsInjector(KeystrokeInjector):
    """Backend de Windows — usa pyautogui."""

    def __init__(self) -> None:
        try:
            import pyautogui  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "Falta pyautogui en Windows. Instalá con: pip install pyautogui"
            ) from exc
        import pyautogui
        self._pg = pyautogui

    def focus_app(self, target: str) -> None:
        try:
            from pywinauto import Desktop
            windows = Desktop(backend="uia").windows()
            for w in windows:
                if target.lower() in w.window_text().lower():
                    w.set_focus()
                    time.sleep(0.5)
                    return
        except ImportError:
            print(f"[warn] pywinauto no instalado — abrí {target} manualmente al frente", file=sys.stderr)
            time.sleep(2)

    def type_text(self, text: str) -> None:
        if not text:
            return
        self._pg.typewrite(text, interval=0.01)

    def press_tab(self) -> None:
        self._pg.press("tab")

    def press_enter(self) -> None:
        self._pg.press("enter")


def make_injector() -> KeystrokeInjector:
    system = platform.system()
    if system == "Darwin":
        return MacOSInjector()
    if system == "Linux":
        return LinuxInjector()
    if system == "Windows":
        return WindowsInjector()
    raise RuntimeError(f"OS no soportado: {system}")


# ── Bucle principal de tipeo ──────────────────────────────────────────────────


def type_rows(
    rows: Iterable[list[str]],
    injector: KeystrokeInjector,
    delay: float = 0.5,
    progress: bool = True,
) -> int:
    count = 0
    rows_list = list(rows)
    total = len(rows_list)
    for idx, row in enumerate(rows_list, start=1):
        if progress:
            preview = " | ".join(row[:3]) + ("…" if len(row) > 3 else "")
            print(f"[{idx}/{total}] {preview}", flush=True)
        for cell_idx, cell in enumerate(row):
            injector.type_text(cell)
            if cell_idx < len(row) - 1:
                injector.press_tab()
            else:
                injector.press_enter()
        count += 1
        time.sleep(delay)
    return count


# ── CLI ───────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Tipea un .xlsx en la app que esté al frente."
    )
    parser.add_argument("xlsx", type=Path, help="Path al archivo .xlsx")
    parser.add_argument(
        "--target", default="chrome",
        help="App a enfocar antes de tipear (chrome/safari/firefox/excel/...). Default: chrome.",
    )
    parser.add_argument(
        "--sheet", default=None,
        help="Nombre o índice (0-based) de la hoja a leer. Default: primera.",
    )
    parser.add_argument("--start-row", type=int, default=1, help="Fila inicial (1-indexed). Default: 1.")
    parser.add_argument("--end-row", type=int, default=None, help="Fila final inclusive. Default: hasta el final.")
    parser.add_argument("--start-col", type=int, default=1, help="Columna inicial. Default: 1.")
    parser.add_argument("--end-col", type=int, default=None, help="Columna final inclusive. Default: hasta el final.")
    parser.add_argument("--delay", type=float, default=0.5, help="Segundos entre filas. Default: 0.5.")
    parser.add_argument("--no-header", action="store_true", help="Omite la primera fila del rango.")
    parser.add_argument("--start-cell", default=None, help="Antes de tipear, ir a esta celda (ej: A1). Solo Google Sheets.")
    parser.add_argument("--dry-run", action="store_true", help="Solo imprime lo que tipearía, sin tocar el teclado.")

    args = parser.parse_args()

    if not args.xlsx.exists():
        parser.error(f"Archivo no existe: {args.xlsx}")

    # Sheet puede ser int o str
    sheet: str | int | None = args.sheet
    if isinstance(sheet, str) and sheet.isdigit():
        sheet = int(sheet)

    rows = read_xlsx(
        args.xlsx,
        sheet=sheet,
        start_row=args.start_row,
        end_row=args.end_row,
        start_col=args.start_col,
        end_col=args.end_col,
        no_header=args.no_header,
    )

    if args.dry_run:
        print(f"Dry-run — {len(rows)} filas:")
        for idx, row in enumerate(rows, 1):
            print(f"  {idx:3}: {row}")
        return 0

    print(f"Tipeando {len(rows)} filas en '{args.target}' (delay={args.delay}s)…")
    print("⚠ NO toques el teclado durante la ejecución.")

    injector = make_injector()
    injector.focus_app(args.target)

    if args.start_cell:
        injector.go_to_cell(args.start_cell)

    count = type_rows(rows, injector, delay=args.delay)
    print(f"✓ Listo. {count} filas tipeadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

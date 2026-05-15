# Ejemplo: migrar a Google Sheets en Chrome

## Paso a paso

### 1. Preparar el destino

- Abrí **Chrome** (o Brave/Arc/Edge).
- Abrí la hoja de Google Sheets a la que querés migrar.
- Hacé click en la celda **A1**.

### 2. Volver a la Terminal

Sin tocar más nada en Chrome, abrí tu terminal.

### 3. Ejecutar

```bash
python3 ~/.claude/skills/xlsx-to-sheets-typer/scripts/type_xlsx.py \
  ~/Desktop/inventario.xlsx \
  --target chrome \
  --delay 1.0
```

### 4. Qué pasa

1. El script activa la ventana de Chrome.
2. Lee el `.xlsx` con openpyxl.
3. Por cada fila: tipea cada celda → presiona Tab entre celdas → Enter al final.
4. Espera 1 segundo entre filas.
5. Cuando termina, deja el cursor en la celda siguiente a la última.

### 5. Tips

- Si tenés muchas hojas en Chrome, el script enfoca la **última activa** de Chrome. Asegurate de tener Google Sheets en primer plano ANTES.
- Si la celda inicial NO es A1, podés moverte manualmente al inicio o usar `--start-cell A1` (la skill intenta Cmd+↑ y Cmd+← para garantizar A1).
- Para hojas con headers preexistentes, pasá `--no-header --start-row 2` para saltar la primera fila del xlsx.

## Variante: solo un subset

```bash
# Solo filas 5 a 50, columnas B a F
python3 scripts/type_xlsx.py inventario.xlsx \
  --target chrome \
  --start-row 5 --end-row 50 \
  --start-col 2 --end-col 6
```

## Variante: dry-run para revisar antes

```bash
python3 scripts/type_xlsx.py inventario.xlsx --dry-run
```

Salida:
```
Dry-run — 11 filas:
    1: ['ID', 'Marca', 'Modelo', 'Año', 'Color', ...]
    2: ['1', 'Toyota', 'Hilux', '2023', 'Blanco', ...]
    3: ['2', 'Nissan', 'Sentra', '2022', 'Gris Plata', ...]
    ...
```

Si todo se ve bien, sacá el `--dry-run` y ejecutá real.

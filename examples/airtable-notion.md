# Ejemplo: Airtable y Notion tables

Esta skill no es exclusiva de Google Sheets — funciona con cualquier app que tenga celdas editables y respete `Tab` (avanzar columna) + `Enter` (avanzar fila).

## Airtable

1. Abrí Airtable, base destino → la grid view.
2. Click en la primera celda donde querés que entren los datos.
3. **Ojo**: Airtable a veces interpreta `Enter` como "abrir expand modal". Antes de correr la skill, asegurate de tener seleccionada la celda (no expandida).

```bash
python3 scripts/type_xlsx.py datos.xlsx --target chrome --delay 0.7
```

Si Airtable se "atora" abriendo el expand modal en alguna fila, baja el `--delay` a `0.3` para que la skill sea más rápida que la animación del modal.

## Notion (database)

1. Abrí Notion → base de datos en vista tabla.
2. Click en la primera celda.
3. **Importante**: Notion NO tiene Tab → siguiente columna por default. Hay que cambiar a otra cosa o usar atajos del autor.

Workaround: usá una **vista de tabla simple** (no database) y la skill funciona. Para database real, considerá el copy-paste de TSV (Notion lo soporta nativamente).

## Excel Online (browser)

1. Abrí Excel en `office.com` o `outlook.live.com`.
2. Click en A1.
3. Asegurate de estar en modo **edit**, no **read-only**.

```bash
python3 scripts/type_xlsx.py datos.xlsx --target edge --delay 0.5
```

`--target edge` activa Microsoft Edge en macOS. En Windows usar el nombre exacto de la ventana.

## Apps nativas (no browser)

- **Numbers**: `--target numbers`
- **Microsoft Excel desktop**: `--target excel`

Funciona igual — la skill solo necesita Tab + Enter para avanzar entre celdas.

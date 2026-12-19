# Embudo de reservas

[Abrir el tablero](https://magneticjuan.github.io/booking-funnel-lab/?lang=es) · [English](README.md) · [Ver la consulta SQL](sql/funnel.sql)

De las cotizaciones que enviamos en un mes, ¿cuántas se convirtieron en reservas confirmadas y cuántas se pagaron? Construí este tablero para que el denominador, la fecha de corte y la consulta se puedan revisar juntos. Todos los registros se generaron para este ejemplo de portafolio.

## Entregable, resultado y aplicación

- **Entregable.** Un tablero interactivo, un endpoint en FastAPI y una consulta SQL que sigue cada cotización hasta la reserva y el pago. La API y el tablero comparten el cálculo.
- **Resultado de la demo.** De 78 cotizaciones enviadas por el canal de búsqueda en marzo, 37 llegaron a confirmarse y 18 se pagaron hasta el corte. La conversión de búsqueda fue del **23,1 %**, frente al **44,7 %** del canal directo.
- **Aplicación.** En su revisión semanal, un equipo de reservas podría ver que 41 cotizaciones de búsqueda se quedaron antes de la confirmación y que 19 reservas confirmadas seguían pendientes de pago al corte. Así puede revisar el seguimiento de las cotizaciones y contactar a los clientes con pagos pendientes como dos tareas distintas.

## Cómo se calculan los indicadores

- **Cohorte.** Una cotización pertenece al período en que se envió. Se incluye la fecha de inicio y se excluye la fecha final del período.
- **Etapas.** Cada cotización se cuenta una vez por etapa. La reserva cuenta desde su confirmación y el pago cuenta cuando está liquidado, en la fecha de confirmación o después. Ambos eventos se observan hasta el 15 de mayo de 2025, inclusive, aunque esa fecha sea posterior al período de cotización. Las confirmaciones o pagos repetidos se cuentan una vez por cotización.
- **Conversión.** Reservas pagadas divididas por cotizaciones enviadas, por canal y para el total. Una cohorte vacía tiene conteos de cero y una conversión indefinida. El porcentaje general se calcula con los conteos totales.

La [consulta en SQLite](sql/funnel.sql) alimenta la [API en FastAPI](app.py) y el [script de generación](build_pages.py) para GitHub Pages. El tablero público lee los archivos JSON que genera ese script. El tablero local y la API usan la misma función de cálculo en Python.

## Ejecución local

Con Python 3.11 o superior, crea un entorno con `python -m venv .venv` desde la raíz del repositorio. Actívalo con `.venv\Scripts\Activate.ps1` en PowerShell o `source .venv/bin/activate` en Bash. Luego ejecuta

```sh
python -m pip install -r requirements.txt
python -m uvicorn app:app
```

Abre el [tablero](http://127.0.0.1:8000/?lang=es), la [documentación de la API](http://127.0.0.1:8000/api/docs) o [los resultados de marzo](http://127.0.0.1:8000/api/funnel?period=2025-03). El parámetro `period` admite `all`, `2025-02`, `2025-03` y `2025-04`. La respuesta incluye las fechas de la cohorte, la fecha de corte, los totales y el detalle por canal. `conversion_pct` va de 0 a 100 y devuelve `null` cuando la cohorte está vacía.

Para regenerar los datos de la demo y correr las pruebas de pagos duplicados, períodos vacíos y consistencia entre la API y los archivos publicados, ejecuta

```sh
python build_pages.py
python -m pip install httpx==0.27.2
python -m unittest discover -s tests -v
```

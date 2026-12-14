# SRA – Sistema de Reservas Académicas

Equipo [número] · ITSA 2440 – Principios de Diseño de Software

Sistema de consola para reservar salas, laboratorios y tutorías. Está hecho en Python con tres capas (Presentación, Negocio e Infraestructura) y guarda los datos en archivos JSON.

## Requisitos previos

- Python 3.11 o superior ([python.org/downloads](https://www.python.org/downloads/)).
  Para comprobar la versión: `python --version`
- pytest (solo para las pruebas).

## Cómo ejecutar

1. Descargue o clone el repositorio:
   ```
   git clone https://github.com/AdrianaM2S/ITSA2440.ProyectoFinal
   cd [repositorio]
   ```
2. Ejecute el programa:
   ```
   python main.py
   ```
   En macOS o Linux puede que necesite usar `python3 main.py`.
3. Use el menú escribiendo el número de la opción.

La primera vez, el sistema crea la carpeta `datos/` con los datos de ejemplo.

## Cómo ejecutar las pruebas

```
pip install -r requirements.txt
pytest -v
```

Resultado esperado: `12 passed`.

Las pruebas también se ejecutan solas en GitHub Actions cada vez que se hace un push (archivo `.github/workflows/pruebas.yml`).

## Datos de ejemplo

| Tipo | Datos |
|---|---|
| Espacios | 1 Sala A (capacidad 8, 08:00–18:00) · 2 Laboratorio 2 (24, 07:00–21:00) · 3 Tutoría Matemáticas (3, 09:00–17:00) |
| Usuarios | 1 Ana Rivera (estudiante) · 2 Prof. Luis Torres (personal) |
| Reservas | #1 de ayer (vence al iniciar, para ver la alerta) · #2 de mañana |

Los datos se guardan en `datos/`:

- `espacios.json`, `usuarios.json` y `reservas.json`: los datos del sistema.
- `correos_simulados.txt`: los correos simulados que se enviaron.
- `reporte_uso.pdf.txt`: el reporte guardado en archivo, que funciona como PDF simulado.

Para volver a empezar con los datos de ejemplo, borre la carpeta `datos/`.

## Estructura del proyecto

```
main.py                    ← raíz de composición: crea y conecta las clases concretas
sra/
├── presentacion/menu.py   ← menú de consola
├── negocio/               ← entidades, reglas RN1–RN4, servicios e interfaces
│   ├── entidades.py
│   ├── interfaces.py
│   ├── reglas.py
│   └── servicios.py
└── infraestructura/       ← repositorios JSON y en memoria, correo simulado, reportes, reloj
tests/                     ← pruebas con pytest
.github/workflows/         ← flujo de CI
```

## Integrantes

- Yareliz O. Catalán Velázquez - R00609515
- Adriana M. Marrero Sanchez - R00627200

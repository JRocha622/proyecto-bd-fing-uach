# Sistema de Gestión de Préstamos de Equipos y Laboratorios — FING UACH

Proyecto final de Base de Datos desarrollado para la **Facultad de Ingeniería (FING)** de la **Universidad Autónoma de Chihuahua (UACH)**. Consiste en una aplicación de escritorio conectada a **Oracle Database 23 Free** que centraliza el inventario de equipos, el padrón de estudiantes, los laboratorios, las carreras y el control transaccional de préstamos y devoluciones.

## Datos del Proyecto
- **Alumno:** Juan David Rocha Montelongo (Matrícula: `367910`)
- **Docente:** De Lira Miramontes José Saúl
- **Institución:** Universidad Autónoma de Chihuahua — Facultad de Ingeniería

## Tecnologías Utilizadas
- **Base de Datos:** Oracle Database 23 Free (esquema de 6 tablas normalizadas hasta BCNF)
- **Lenguaje:** Python 3.12
- **Interfaz Gráfica:** Tkinter / ttk
- **Conector Oracle:** `python-oracledb`

## Contenido del Repositorio
- `script_bd_fing.sql` — Script DDL/DML con las 6 tablas (`CARRERAS`, `ESTUDIANTES`, `LABORATORIOS`, `EQUIPOS`, `PRESTAMOS`, `DETALLES_PRESTAMO`), restricciones y datos de prueba.
- `app_fing.py` — Aplicación de escritorio con inicio de sesión por roles y operaciones CRUD completas.
- `Manual_Tecnico.pdf` — Documentación técnica, normalización BCNF, reglas de negocio y diagramas UML (E-R, Clases, Casos de Uso y Actividades).
- `Manual_Usuario.pdf` — Guía paso a paso de operación del sistema con capturas de pantalla.

## Ejecución Rápida
1. Ejecutar `script_bd_fing.sql` en Oracle Database 23 Free (`localhost:1521/FREEPDB1`).
2. Instalar el conector de Oracle para Python:
   ```bash
   pip install oracledb

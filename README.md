# Evaluación Sumativa Unidad 3 — Programación Orientada a Objetos (`CDS-0201`)

**Institución:** ESPAM MFL • Carrera de Ingeniería en Desarrollo de Software (Modalidad En Línea)  
**Docente:** Ing. Luiggi Alexander Jalca Saltos  
**Sesión:** 24 — Miércoles 30 de diciembre de 2026 (`19:00 – 22:00` • 3 horas)  
**Dominio:** Recepción de Materia Prima (MP) — evolución del caso de la Hackathon de Unidad 1  
**Herramientas de IA Evaluadas (Pregunta 7):** `HERRAMIENTAS DE EVALUACIÓN AUTOMÁTICA`

## Objetivo de la Práctica

Aplicar manejo estructurado de excepciones de negocio, análisis estático, refactorización, principios **SOLID** y **Clean Code** sobre el proceso de **Recepción de Materia Prima (MP)**, creando desde cero una **skill de agente** y un **hook validador automático** en `.agents/`.

## Estructura del Proyecto Base

- Entidades: `src/Producto.java`, `src/Balanza.java`, `src/Barco.java`, `src/Digitador.java`, `src/Recepcion.java`, `src/RecepcionDetalle.java`.
- Excepciones de negocio: `src/RecepcionMpException.java`, `src/DatosRecepcionInvalidosException.java`, `src/PesoFueraDeRangoException.java`.
- Abstracción DIP/ISP: `src/NotificadorRecepcion.java` y `src/NotificadorConsola.java`.
- Bloques `TODO`: `src/ValidadorRecepcionMp.java` (`TODO 1`) y `src/ServicioRecepcionMp.java` (`TODO 2`).
- Programa de prueba: `src/AppEvaluacionPooU3.java`.

## Actividades a Realizar (Pregunta 7 — 3.00 pts)

1. **`TODO 1` (`src/ValidadorRecepcionMp.java`):** Implemente cláusulas de guarda defensivas validando objetos nulos, textos vacíos, peso mayor a `PESO_MINIMO_PERMITIDO` y rango `[pesoMinimo, pesoMaximo]`, lanzando `DatosRecepcionInvalidosException` o `PesoFueraDeRangoException`.
2. **`TODO 2` (`src/ServicioRecepcionMp.java`):** Controle por separado `PesoFueraDeRangoException` y `DatosRecepcionInvalidosException` dentro de `registrarLote(...)`, conservando la inyección de dependencias por constructor (`DIP`/`SRP`), agregando el detalle solo si es válido y notificando mediante `NotificadorRecepcion`.
3. **`1 SKILL` (creada por el estudiante):** Cree desde cero su propia skill de agente (por ejemplo, en `.agents/skills/controlar-excepciones-mp/SKILL.md`) que guíe la revisión de código estático y la refactorización del caso Recepción de MP para asegurar el control explícito de todas las excepciones con los métodos de la Unidad 3 (cláusulas de guarda, excepciones específicas, sin `catch` vacíos ni genéricos).
4. **`1 HOOK` (creado por el estudiante en `.agents/`):** Cree y configure desde cero su propio hook en `.agents/` (por ejemplo, `.agents/hooks.json` y un script validador en Python dentro de `.agents/`) que inspeccione los archivos `.java` generados por el agente y **valide automáticamente el cumplimiento de principios SOLID y Clean Code** (bloqueando `catch` vacíos o genéricos `Exception`/`Throwable`, violaciones de `DIP` al instanciar dependencias concretas dentro de `ServicioRecepcionMp`, variables de una sola letra, métodos extensos o marcos decorativos en consola).

## Compilación y Ejecución

```bash
javac -encoding UTF-8 -d bin src/*.java
java -cp bin AppEvaluacionPooU3
```

## Entrega en GitHub (Flujo Completo Obligatorio)

En su **repositorio público en GitHub**, aplique el flujo completo: **`Incidencia (Issue) → rama → commit → Pull Request (PR) → main`**. Incluya su código resuelto y la carpeta `.agents/` con la skill y el hook creados por usted. Pegue la URL pública de su repositorio en la **Pregunta 7** del cuestionario en Moodle.

## Pregunta 8 — Informe PDF con Uso de IA (1.00 pt)

Adjunte su informe en formato PDF (usando `Plantilla_Informe_Practica_Con_IA_ESPAM.docx`, incluyendo los 6 puntos `4.1`–`4.6` de declaración ética ESPAM MFL, evidencias del flujo completo en GitHub `Incidencia → rama → commit → PR → main`, ejecución del proyecto, prueba del hook creado y enlace al repositorio público) dentro de la **Pregunta 8** del mismo cuestionario.

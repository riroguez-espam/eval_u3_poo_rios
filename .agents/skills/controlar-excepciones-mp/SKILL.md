---
name: controlar-excepciones-mp
description: >-
  Guides static code review and refactoring of the Recepcion de Materia Prima
  (MP) Java codebase using Unidad 3 exception handling, guard clauses, SOLID
  principles (DIP/SRP), and Clean Code. Use when reviewing, validating, or
  refactoring classes in the Recepcion de MP domain.
---

# Controlar Excepciones de Recepción de MP

Procedimiento para revisar estáticamente y refactorizar el proyecto **Recepción de Materia Prima (MP)** asegurando el manejo explícito de excepciones de negocio, principios **SOLID** y **Clean Code**.

## Jerarquía de Excepciones del Dominio

- `RecepcionMpException`: excepción base comprobada (*checked*) del proceso de recepción.
- `DatosRecepcionInvalidosException`: datos nulos, textos vacíos/en blanco o peso no válido (`NaN` o `<= PESO_MINIMO_PERMITIDO`).
- `PesoFueraDeRangoException`: peso válido numéricamente pero fuera del rango `[pesoMinimo, pesoMaximo]` del producto.

## Procedimiento de Revisión y Refactorización

### 1. Inspeccionar cláusulas de guarda en `ValidadorRecepcionMp`

Verificar que `validar(RecepcionDetalle detalle)` aplique validación defensiva temprana lanzando excepciones específicas:

- `detalle == null` → `DatosRecepcionInvalidosException`.
- `producto == null` o `balanza == null` → `DatosRecepcionInvalidosException`.
- `producto.getEspecie()`, `producto.getNombre()` o `balanza.getNombre()` nulos/vacíos/en blanco → `DatosRecepcionInvalidosException`.
- `Double.isNaN(peso)` o `peso <= PESO_MINIMO_PERMITIDO` → `DatosRecepcionInvalidosException`.
- `peso < producto.getPesoMinimo()` o `peso > producto.getPesoMaximo()` → `PesoFueraDeRangoException`.

Si `validar` supera 30 líneas efectivas, descomponer en métodos privados cohesivos (`validarDatosObligatorios`, `validarPeso`, `esTextoVacio`) para respetar **SRP** y el límite del hook validador.

### 2. Auditar control de excepciones e inyección en `ServicioRecepcionMp`

- Confirmar que `ServicioRecepcionMp` conserve la **inyección por constructor** de `ValidadorRecepcionMp` y `NotificadorRecepcion` (**DIP**). No permitir `new` de dependencias concretas dentro del servicio.
- Invocar `validador.validar(detalle)` (verificando antes `recepcion != null`) dentro de `try`.
- Agregar el detalle a `recepcion`, llamar a `notificador.notificar(...)` y retornar `true` **únicamente** cuando la validación sea exitosa.
- Capturar **por separado** las excepciones específicas:
  1. `PesoFueraDeRangoException`
  2. `DatosRecepcionInvalidosException`
  3. `RecepcionMpException` (únicamente si es requerido como excepción *checked* base del dominio).
- Prohibir bloques `catch` vacíos y `catch` genéricos (`Exception` o `Throwable`).
- Reportar el rechazo en **una sola línea** sin marcos decorativos y retornar `false`.

### 3. Verificar SOLID y Clean Code

| Criterio | Permitido | Bloqueado |
| --- | --- | --- |
| Bloques `catch` | Excepciones específicas con mensaje en una línea | `catch` vacío, `catch (Exception ...)`, `catch (Throwable ...)` |
| Dependencias (DIP) | Inyección por constructor (`NotificadorRecepcion`) | Instanciar `new NotificadorConsola()` o `new ValidadorRecepcionMp()` dentro de `ServicioRecepcionMp` |
| Nombres de variables | Descriptivos (`errorRango`, `detalle`, `peso`) | Nombres de una sola letra (`e`, `x`, `d`, `i`) |
| Tamaño de métodos | `<= 30` líneas efectivas por método | Métodos monolíticos `> 30` líneas |
| Salida en consola | Texto directo y conciso | Marcos decorativos (`===`, `---`, `***`, caracteres box-drawing) |

### 4. Validar automáticamente y ejecutar pruebas

1. Ejecutar el hook validador en modo CLI sobre todo `src/`:
   ```bash
   python3 .agents/scripts/validar_solid_clean_code.py src/
   ```
   Confirmar salida `Validación SOLID y Clean Code aprobada sin violaciones.` (código `0`).
2. Compilar y ejecutar la aplicación principal:
   ```bash
   javac -encoding UTF-8 -d bin src/*.java && java -cp bin AppEvaluacionPooU3
   ```
   Resultado esperado:
   - `Resultado lotes -> valido=true, excedido=false, sinBalanza=false`
   - `Total detalles aceptados: 1`
3. Si existe un directorio temporal `bin/`, evitar subirlo al repositorio salvo indicación explícita.

## Criterio de Finalización

- Cero violaciones reportadas por [validar_solid_clean_code.py](../../scripts/validar_solid_clean_code.py).
- Compilación limpia con `javac -encoding UTF-8` sin errores.
- Salida esperada en `AppEvaluacionPooU3` con manejo explícito de excepciones y notificación solo para lotes válidos.
- Cambios integrados mediante el flujo GitHub: `Issue → rama → commit → Pull Request → main`.

#!/usr/bin/env python3
"""Hook validador de principios SOLID y Clean Code para archivos Java (.java).

Modos de uso:
1. Modo hook Antigravity (PreToolUse): lee JSON por stdin y emite JSON
   {"decision": "allow"} o {"decision": "deny", "reason": "..."} por stdout.
2. Modo CLI (verificación manual): python3 validar_solid_clean_code.py <ruta.java|carpeta>...
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

MAX_METODO_LINEAS = 30
EXCEPCIONES_GENERICAS = {"Exception", "Throwable"}
PALABRAS_CLAVE_EXCLUIDAS = {
    "abstract",
    "assert",
    "boolean",
    "break",
    "byte",
    "case",
    "catch",
    "char",
    "class",
    "const",
    "continue",
    "default",
    "do",
    "double",
    "else",
    "enum",
    "extends",
    "false",
    "final",
    "finally",
    "float",
    "for",
    "goto",
    "if",
    "implements",
    "import",
    "instanceof",
    "int",
    "interface",
    "long",
    "native",
    "new",
    "null",
    "package",
    "private",
    "protected",
    "public",
    "return",
    "short",
    "static",
    "strictfp",
    "super",
    "switch",
    "synchronized",
    "this",
    "throw",
    "throws",
    "transient",
    "true",
    "try",
    "var",
    "void",
    "volatile",
    "while",
}

PATRON_MARCO_DECORATIVO = re.compile(
    r"(={3,}|-{3,}|\*{3,}|#{3,}|\+{3,}|~{3,}|_{3,}|[─═┌┐└┘│║╔╗╚╝├┤┬┴┼█▓▒░]{2,})"
)

PATRON_CATCH = re.compile(r"\bcatch\s*\(([^)]*)\)\s*\{")
PATRON_VAR_LOCAL_O_CAMPO = re.compile(
    r"""
    (?:^|[;{(,])\s*
    (?:(?:public|protected|private|static|final|transient|volatile)\s+)*
    (?:[A-Za-z_][A-Za-z0-9_.]*(?:<[^>;{}()]*>)?(?:\s*\[\s*\])*)\s+
    ([A-Za-z_])\s*
    (?=[=,;):])
    """,
    re.VERBOSE | re.MULTILINE,
)
PATRON_FIRMA_METODO = re.compile(
    r"""
    (?:public|protected|private|static|final|synchronized|abstract|\s)+
    (?:[A-Za-z_][A-Za-z0-9_.]*(?:<[^>{}()]*>)?(?:\s*\[\s*\])*\s+)?
    ([A-Za-z_][A-Za-z0-9_]*)\s*
    \([^;{}]*\)\s*
    (?:throws\s+[^{;]+)?
    \{
    """,
    re.VERBOSE,
)
PATRON_NEW_SERVICIO_DIP = re.compile(
    r"\bnew\s+(ValidadorRecepcionMp|NotificadorConsola|[A-Za-z0-9_]*(?:Validador|Notificador)[A-Za-z0-9_]*)\s*\("
)
PATRON_SALIDA_CONSOLA = re.compile(
    r"(?:System\.(?:out|err)\.(?:print|println|printf)|\.notificar)\s*\(([^;]*)\)",
    re.DOTALL,
)
PATRON_CADENA_JAVA = re.compile(r'"((?:\\.|[^"\\])*)"')


def limpiar_codigo_y_preservar_lineas(codigo: str) -> str:
    """Elimina comentarios y contenido de literales de texto/carácter preservando saltos de línea."""
    resultado: list[str] = []
    indice = 0
    longitud = len(codigo)

    while indice < longitud:
        actual = codigo[indice]
        siguiente = codigo[indice + 1] if indice + 1 < longitud else ""

        if actual == "/" and siguiente == "/":
            indice += 2
            while indice < longitud and codigo[indice] != "\n":
                indice += 1
            continue

        if actual == "/" and siguiente == "*":
            indice += 2
            while indice < longitud and not (
                codigo[indice] == "*" and indice + 1 < longitud and codigo[indice + 1] == "/"
            ):
                if codigo[indice] == "\n":
                    resultado.append("\n")
                indice += 1
            indice += 2
            continue

        if actual == '"':
            resultado.append('"')
            indice += 1
            while indice < longitud and codigo[indice] != '"':
                if codigo[indice] == "\\" and indice + 1 < longitud:
                    if codigo[indice + 1] == "\n":
                        resultado.append("\n")
                    indice += 2
                    continue
                if codigo[indice] == "\n":
                    resultado.append("\n")
                indice += 1
            if indice < longitud:
                resultado.append('"')
                indice += 1
            continue

        if actual == "'":
            resultado.append("'")
            indice += 1
            while indice < longitud and codigo[indice] != "'":
                if codigo[indice] == "\\" and indice + 1 < longitud:
                    indice += 2
                    continue
                indice += 1
            if indice < longitud:
                resultado.append("'")
                indice += 1
            continue

        resultado.append(actual)
        indice += 1

    return "".join(resultado)


def encontrar_llave_cierre(texto: str, pos_llave_abierta: int) -> int:
    """Retorna el índice de la llave de cierre correspondiente o -1 si no existe."""
    profundidad = 0
    for pos in range(pos_llave_abierta, len(texto)):
        if texto[pos] == "{":
            profundidad += 1
        elif texto[pos] == "}":
            profundidad -= 1
            if profundidad == 0:
                return pos
    return -1


def numero_linea(texto: str, posicion: int) -> int:
    return texto.count("\n", 0, posicion) + 1


def validar_catches(codigo_limpio: str) -> list[str]:
    violaciones: list[str] = []
    for coincidencia in PATRON_CATCH.finditer(codigo_limpio):
        linea = numero_linea(codigo_limpio, coincidencia.start())
        parametros = coincidencia.group(1).strip()
        pos_apertura = coincidencia.end() - 1
        pos_cierre = encontrar_llave_cierre(codigo_limpio, pos_apertura)
        cuerpo = codigo_limpio[pos_apertura + 1 : pos_cierre].strip() if pos_cierre != -1 else ""

        if not cuerpo:
            violaciones.append(
                f"Línea {linea}: bloque catch vacío prohibido ({parametros})."
            )

        sin_final = re.sub(r"\bfinal\b", "", parametros).strip()
        for alternativa in sin_final.split("|"):
            partes = alternativa.strip().split()
            if not partes:
                continue
            tipo_excepcion = partes[0].split(".")[-1]
            if tipo_excepcion in EXCEPCIONES_GENERICAS:
                violaciones.append(
                    f"Línea {linea}: catch genérico '{tipo_excepcion}' prohibido; "
                    "capture excepciones específicas de negocio."
                )
    return violaciones


def validar_dip_servicio(nombre_archivo: str, codigo_limpio: str) -> list[str]:
    violaciones: list[str] = []
    es_servicio = (
        nombre_archivo == "ServicioRecepcionMp.java"
        or re.search(r"\bclass\s+ServicioRecepcionMp\b", codigo_limpio) is not None
    )
    if not es_servicio:
        return violaciones

    for coincidencia in PATRON_NEW_SERVICIO_DIP.finditer(codigo_limpio):
        linea = numero_linea(codigo_limpio, coincidencia.start())
        clase_instanciada = coincidencia.group(1)
        violaciones.append(
            f"Línea {linea}: violación de DIP en ServicioRecepcionMp al instanciar "
            f"'{clase_instanciada}' directamente; use inyección por constructor."
        )
    return violaciones


def validar_variables_una_letra(codigo_limpio: str) -> list[str]:
    violaciones: list[str] = []
    vistas: set[tuple[int, str]] = set()

    for coincidencia in PATRON_VAR_LOCAL_O_CAMPO.finditer(codigo_limpio):
        identificador = coincidencia.group(1)
        linea = numero_linea(codigo_limpio, coincidencia.start(1))
        prefijo = codigo_limpio[max(0, coincidencia.start() - 12) : coincidencia.start(1)]
        if re.search(r"\b(return|throw|case|package|import|new)\s+$", prefijo):
            continue
        if re.search(r"\b(return|throw|case|package|import|new)\s+[A-Za-z_][A-Za-z0-9_.]*\s*$", prefijo):
            continue
        clave = (linea, identificador)
        if clave not in vistas:
            vistas.add(clave)
            violaciones.append(
                f"Línea {linea}: variable de una sola letra '{identificador}' prohibida "
                "(use un nombre descriptivo)."
            )

    for coincidencia in PATRON_CATCH.finditer(codigo_limpio):
        parametros = coincidencia.group(1).strip()
        partes = parametros.split()
        if len(partes) >= 2:
            nombre_exc = partes[-1].strip()
            if len(nombre_exc) == 1 and nombre_exc.isalpha():
                linea = numero_linea(codigo_limpio, coincidencia.start())
                clave = (linea, nombre_exc)
                if clave not in vistas:
                    vistas.add(clave)
                    violaciones.append(
                        f"Línea {linea}: variable de excepción de una sola letra '{nombre_exc}' "
                        "prohibida (use un nombre descriptivo)."
                    )

    return violaciones


def validar_metodos_extensos(codigo_limpio: str) -> list[str]:
    violaciones: list[str] = []
    for coincidencia in PATRON_FIRMA_METODO.finditer(codigo_limpio):
        nombre_metodo = coincidencia.group(1)
        if nombre_metodo in PALABRAS_CLAVE_EXCLUIDAS:
            continue
        pos_apertura = coincidencia.end() - 1
        pos_cierre = encontrar_llave_cierre(codigo_limpio, pos_apertura)
        if pos_cierre == -1:
            continue
        cuerpo = codigo_limpio[pos_apertura + 1 : pos_cierre]
        lineas_efectivas = sum(1 for ln in cuerpo.splitlines() if ln.strip())
        if lineas_efectivas > MAX_METODO_LINEAS:
            linea = numero_linea(codigo_limpio, coincidencia.start(1))
            violaciones.append(
                f"Línea {linea}: método '{nombre_metodo}' extenso ({lineas_efectivas} líneas "
                f"efectivas; máximo permitido: {MAX_METODO_LINEAS})."
            )
    return violaciones


def validar_marcos_decorativos(codigo_original: str) -> list[str]:
    violaciones: list[str] = []
    codigo_sin_comentarios = re.sub(
        r"//[^\n]*|/\*.*?\*/",
        lambda match: "\n" * match.group(0).count("\n"),
        codigo_original,
        flags=re.DOTALL,
    )
    for llamada in PATRON_SALIDA_CONSOLA.finditer(codigo_sin_comentarios):
        argumentos = llamada.group(1)
        for cadena in PATRON_CADENA_JAVA.finditer(argumentos):
            texto = cadena.group(1)
            if PATRON_MARCO_DECORATIVO.search(texto):
                linea = numero_linea(codigo_sin_comentarios, llamada.start() + cadena.start())
                violaciones.append(
                    f"Línea {linea}: marco decorativo prohibido en salida de consola (\"{texto}\")."
                )
    return violaciones


def validar_codigo_java(ruta_archivo: str, contenido: str) -> list[str]:
    nombre_archivo = os.path.basename(ruta_archivo)
    codigo_limpio = limpiar_codigo_y_preservar_lineas(contenido)

    violaciones: list[str] = []
    violaciones.extend(validar_catches(codigo_limpio))
    violaciones.extend(validar_dip_servicio(nombre_archivo, codigo_limpio))
    violaciones.extend(validar_variables_una_letra(codigo_limpio))
    violaciones.extend(validar_metodos_extensos(codigo_limpio))
    violaciones.extend(validar_marcos_decorativos(contenido))
    return violaciones


def simular_edit_file(ruta: str, args: dict) -> str | None:
    archivo = Path(ruta)
    if not archivo.is_file():
        return None
    contenido = archivo.read_text(encoding="utf-8")

    ediciones = args.get("Edits")
    if isinstance(ediciones, list) and ediciones:
        for edicion in ediciones:
            objetivo = edicion.get("Target", "")
            reemplazo = edicion.get("Replacement", "")
            if objetivo and objetivo in contenido:
                contenido = contenido.replace(objetivo, reemplazo)
        return contenido

    objetivo = args.get("Target", "")
    reemplazo = args.get("Replacement", "")
    if objetivo and objetivo in contenido:
        return contenido.replace(objetivo, reemplazo)
    return contenido


def ejecutar_modo_hook() -> int:
    crudo = sys.stdin.read().strip()
    if not crudo:
        print(json.dumps({"decision": "allow"}))
        return 0

    try:
        payload = json.loads(crudo)
    except json.JSONDecodeError:
        print(json.dumps({"decision": "allow"}))
        return 0

    tool_call = payload.get("toolCall", {})
    nombre_herramienta = tool_call.get("name", "")
    args = tool_call.get("args", {}) or {}
    ruta = str(args.get("Path", ""))

    if not ruta.endswith(".java"):
        print(json.dumps({"decision": "allow"}))
        return 0

    contenido: str | None = None
    if nombre_herramienta == "write_file":
        contenido = args.get("Content", "")
        if args.get("Append") and Path(ruta).is_file():
            contenido = Path(ruta).read_text(encoding="utf-8") + contenido
    elif nombre_herramienta == "edit_file":
        contenido = simular_edit_file(ruta, args)
    else:
        print(json.dumps({"decision": "allow"}))
        return 0

    if contenido is None:
        print(json.dumps({"decision": "allow"}))
        return 0

    violaciones = validar_codigo_java(ruta, contenido)
    if violaciones:
        detalle = "\n".join(f"- {item}" for item in violaciones)
        respuesta = {
            "decision": "deny",
            "reason": (
                f"Hook validador SOLID/Clean Code bloqueó '{os.path.basename(ruta)}':\n"
                f"{detalle}"
            ),
        }
        print(json.dumps(respuesta, ensure_ascii=False))
        return 0

    print(json.dumps({"decision": "allow"}))
    return 0


def recolectar_archivos_java(rutas: Iterable[str]) -> list[Path]:
    archivos: list[Path] = []
    for ruta_str in rutas:
        ruta = Path(ruta_str)
        if ruta.is_dir():
            archivos.extend(sorted(ruta.rglob("*.java")))
        elif ruta.is_file() and ruta.suffix == ".java":
            archivos.append(ruta)
    return archivos


def ejecutar_modo_cli(argumentos: list[str]) -> int:
    archivos = recolectar_archivos_java(argumentos)
    if not archivos:
        print("No se encontraron archivos .java para validar.")
        return 0

    total_violaciones = 0
    for archivo in archivos:
        contenido = archivo.read_text(encoding="utf-8")
        violaciones = validar_codigo_java(str(archivo), contenido)
        if violaciones:
            total_violaciones += len(violaciones)
            print(f"[BLOQUEADO] {archivo}")
            for item in violaciones:
                print(f"  - {item}")
        else:
            print(f"[OK] {archivo}")

    if total_violaciones > 0:
        print(f"Total de violaciones detectadas: {total_violaciones}")
        return 1

    print("Validación SOLID y Clean Code aprobada sin violaciones.")
    return 0


def main() -> int:
    if len(sys.argv) > 1:
        return ejecutar_modo_cli(sys.argv[1:])
    return ejecutar_modo_hook()


if __name__ == "__main__":
    raise SystemExit(main())

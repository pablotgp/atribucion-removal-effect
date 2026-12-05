"""Ejecuta las consultas de ilustracion/consultas_ga.sql con el CLI bq.

  python ilustracion/ga_consultas.py dry       -> dry run de cada consulta; anota bytes en ilustracion/costes_ga.json
  python ilustracion/ga_consultas.py ejecutar  -> ejecuta con tope de facturación y guarda los CSV en datos/

No ejecuta nada si algún dry run supera LIMITE_BYTES.

Proyecto de Google Cloud: el de la variable de entorno GCP_PROJECT si está definida; si no, el que tenga configurado
gcloud (`gcloud config get-value project`). Hace falta haber iniciado sesión (`gcloud auth login`).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SQL = RAIZ / "ilustracion" / "consultas_ga.sql"
COSTES = RAIZ / "ilustracion" / "costes_ga.json"
DATOS = RAIZ / "datos"
LIMITE_BYTES = 10 * 2**30  # 10 GiB, muy por debajo del nivel gratuito (1 TiB al mes)


def consultas() -> dict[str, str]:
    bloques = re.split(r"^-- @@ (\w+)\s*$", SQL.read_text(encoding="utf-8"), flags=re.M)
    # En una sola línea: bq.cmd (Windows) corta los argumentos en el primer salto de línea.
    # Las consultas no tienen comentarios "--" dentro, así que unir líneas no cambia su significado.
    return {bloques[i]: " ".join(l.strip() for l in bloques[i + 1].strip().splitlines() if l.strip())
            for i in range(1, len(bloques), 2)}


def directorio_sdk() -> str | None:
    """bin del Cloud SDK en ruta corta (bq.cmd falla con espacios en la ruta, p. ej. una carpeta de usuario con un espacio)."""
    exe = shutil.which("bq")
    carpeta = Path(exe).parent if exe else Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Cloud SDK/google-cloud-sdk/bin"
    if not (carpeta / ("bq.cmd" if os.name == "nt" else "bq")).exists():
        return None
    if os.name != "nt":
        return str(carpeta)
    import ctypes
    buf = ctypes.create_unicode_buffer(1024)
    ctypes.windll.kernel32.GetShortPathNameW(str(carpeta), buf, 1024)
    return buf.value


def bq(*args: str) -> str:
    carpeta = directorio_sdk()
    if carpeta is None:
        sys.exit("No se encuentra el CLI bq: instala Google Cloud SDK y autentícate.")
    entorno = {**os.environ, "PATH": carpeta + os.pathsep + os.environ.get("PATH", "")}
    exe = os.path.join(carpeta, "bq.cmd" if os.name == "nt" else "bq")
    proyecto = os.environ.get("GCP_PROJECT")
    globales = [f"--project_id={proyecto}"] if proyecto else []
    r = subprocess.run([exe, *globales, *args], capture_output=True, text=True, env=entorno, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        util = [l for l in (r.stdout + "\n" + r.stderr).splitlines() if l.strip() and "warn" not in l.lower()]
        sys.exit("bq falló:\n" + "\n".join(util))
    return r.stdout


def dry() -> dict:
    costes = {"fecha": date.today().isoformat(), "limite_bytes": LIMITE_BYTES, "consultas": {}}
    for nombre, sql in consultas().items():
        salida = bq("query", "--dry_run", "--use_legacy_sql=false", sql)
        n = int(re.search(r"process (\d+) bytes", salida).group(1))
        costes["consultas"][nombre] = {"bytes": n, "GiB": round(n / 2**30, 4)}
        print(f"{nombre}: {n / 2**30:.4f} GiB")
    COSTES.write_text(json.dumps(costes, indent=1), encoding="utf-8")
    return costes


def ejecutar() -> None:
    costes = dry()
    if any(c["bytes"] > LIMITE_BYTES for c in costes["consultas"].values()):
        sys.exit("Alguna consulta supera el límite: no se ejecuta nada.")
    DATOS.mkdir(exist_ok=True)
    for nombre, sql in consultas().items():
        salida = bq("query", "--use_legacy_sql=false", "--format=csv", "--max_rows=100000000",
                    f"--maximum_bytes_billed={LIMITE_BYTES}", sql)
        (DATOS / f"ga_{nombre}.csv").write_text(salida, encoding="utf-8")
        print(f"datos/ga_{nombre}.csv: {salida.count(chr(10)) - 1} filas")


if __name__ == "__main__":
    {"dry": dry, "ejecutar": ejecutar}[sys.argv[1]]()

"""Lectura de la base de datos y los historiales de VirtualDJ."""
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime

from camelot import a_camelot

_RE_FECHA = re.compile(r"(\d{4})[-_.](\d{2})[-_.](\d{2})")
_RE_ARTISTA = re.compile(r"<artist>(.*?)</artist>", re.S)
_RE_TITULO = re.compile(r"<title>(.*?)</title>", re.S)


def normalizar_ruta(ruta):
    """Ruta en minusculas y con '/' para poder comparar historial contra biblioteca."""
    return ruta.strip().replace("\\", "/").lower()


def _bpm(valor):
    """El campo Bpm de Scan guarda segundos por pulso (0.48 = 125 BPM)."""
    try:
        v = float(valor)
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    return round(60.0 / v, 2) if v < 10 else round(v, 2)


def leer_biblioteca(ruta_xml):
    """Devuelve {ruta_normalizada: dict con ruta, artista, titulo, genero, bpm, clave, camelot}."""
    arbol = ET.parse(ruta_xml)
    canciones = {}
    for song in arbol.getroot().iter("Song"):
        ruta = song.get("FilePath")
        if not ruta:
            continue
        tags = song.find("Tags")
        scan = song.find("Scan")
        bpm = _bpm(scan.get("Bpm")) if scan is not None else None
        clave = scan.get("Key") if scan is not None else None
        if tags is not None and not clave:
            clave = tags.get("Key")
        canciones[normalizar_ruta(ruta)] = {
            "ruta": ruta,
            "artista": (tags.get("Author") if tags is not None else None) or "",
            "titulo": (tags.get("Title") if tags is not None else None) or "",
            "genero": (tags.get("Genre") if tags is not None else None) or "",
            "bpm": bpm,
            "clave": clave,
            "camelot": a_camelot(clave),
        }
    return canciones


def _leer_texto(ruta):
    for codificacion in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            with open(ruta, "r", encoding=codificacion) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    return ""


def _fecha_set(ruta):
    m = _RE_FECHA.search(os.path.basename(ruta))
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass
    return datetime.fromtimestamp(os.path.getmtime(ruta))


def leer_historial(carpeta):
    """Devuelve una lista de sets: {'archivo', 'fecha', 'rutas': [ruta_normalizada, ...]}."""
    sets = []
    for raiz, _, archivos in os.walk(carpeta):
        for nombre in sorted(archivos):
            if not nombre.lower().endswith((".m3u", ".m3u8")):
                continue
            ruta_archivo = os.path.join(raiz, nombre)
            rutas = []
            for linea in _leer_texto(ruta_archivo).splitlines():
                linea = linea.strip()
                if not linea or linea.startswith("#"):
                    continue
                rutas.append(normalizar_ruta(linea))
            sets.append({
                "archivo": nombre,
                "fecha": _fecha_set(ruta_archivo),
                "rutas": rutas,
            })
    sets.sort(key=lambda s: s["fecha"])
    return sets


def transiciones(sets, biblioteca):
    """Pares (A, B) consecutivos donde ambas canciones estan en la biblioteca con BPM y clave."""
    pares = []
    for s in sets:
        previa = None
        for ruta in s["rutas"]:
            cancion = biblioteca.get(ruta)
            usable = cancion is not None and cancion["bpm"] and cancion["camelot"]
            if usable and previa is not None and previa["ruta"] != cancion["ruta"]:
                pares.append((previa, cancion, s["archivo"]))
            previa = cancion if usable else None
    return pares

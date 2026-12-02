"""Conversion de tonalidad musical a notacion Camelot y compatibilidad entre claves."""
import re

_MAYORES = {
    "B": "1B", "F#": "2B", "GB": "2B", "DB": "3B", "C#": "3B", "AB": "4B", "G#": "4B",
    "EB": "5B", "D#": "5B", "BB": "6B", "A#": "6B", "F": "7B", "C": "8B", "G": "9B",
    "D": "10B", "A": "11B", "E": "12B",
}
_MENORES = {
    "G#": "1A", "AB": "1A", "D#": "2A", "EB": "2A", "A#": "3A", "BB": "3A", "F": "4A",
    "C": "5A", "G": "6A", "D": "7A", "A": "8A", "E": "9A", "B": "10A", "F#": "11A",
    "GB": "11A", "C#": "12A", "DB": "12A",
}

_RE_CAMELOT = re.compile(r"^(1[0-2]|[1-9])\s*([ABab])$")
_RE_NOTA = re.compile(r"^([A-Ga-g])\s*([#b]?)\s*(m|min|minor|maj|major)?$")


def a_camelot(clave):
    """Devuelve la clave en Camelot ('8A') o None si no se reconoce."""
    if not clave:
        return None
    clave = clave.strip()
    m = _RE_CAMELOT.match(clave)
    if m:
        return f"{int(m.group(1))}{m.group(2).upper()}"
    m = _RE_NOTA.match(clave)
    if not m:
        return None
    nota = m.group(1).upper() + m.group(2).replace("b", "B")
    sufijo = (m.group(3) or "").lower()
    es_menor = sufijo in ("m", "min", "minor")
    tabla = _MENORES if es_menor else _MAYORES
    return tabla.get(nota)


def _partes(camelot):
    return int(camelot[:-1]), camelot[-1]


def compatible(a, b):
    """True si las claves Camelot son iguales, vecinas (+-1) o relativas (mismo numero, otra letra)."""
    if not a or not b:
        return False
    na, la = _partes(a)
    nb, lb = _partes(b)
    if la == lb:
        dist = min((na - nb) % 12, (nb - na) % 12)
        return dist <= 1
    return na == nb

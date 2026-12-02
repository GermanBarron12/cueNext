"""Cuenta cuantos datos hay para entrenar el modelo.

Uso:
    python contar.py "C:/Users/TU_USUARIO/Documents/VirtualDJ/database.xml" "C:/Users/TU_USUARIO/Documents/VirtualDJ/History"
"""
import sys
from collections import Counter

from vdj_lectura import leer_biblioteca, leer_historial, transiciones

MIN_CANCIONES_SET = 5


def contar(ruta_xml, carpeta_historial):
    biblioteca = leer_biblioteca(ruta_xml)
    sets = leer_historial(carpeta_historial)

    con_bpm = sum(1 for c in biblioteca.values() if c["bpm"])
    con_clave = sum(1 for c in biblioteca.values() if c["camelot"])
    con_ambos = sum(1 for c in biblioteca.values() if c["bpm"] and c["camelot"])
    con_genero = sum(1 for c in biblioteca.values() if c["genero"])

    sets_validos = [s for s in sets if len(s["rutas"]) >= MIN_CANCIONES_SET]
    sabados = [s for s in sets_validos if s["fecha"].weekday() == 5]

    rutas_historial = [r for s in sets_validos for r in s["rutas"]]
    en_biblioteca = sum(1 for r in rutas_historial if r in biblioteca)
    pares = transiciones(sets_validos, biblioteca)
    pares_sabado = transiciones(sabados, biblioteca)

    print("BIBLIOTECA")
    print(f"  Canciones:                {len(biblioteca)}")
    print(f"  Con BPM:                  {con_bpm}")
    print(f"  Con clave reconocida:     {con_clave}")
    print(f"  Con BPM y clave:          {con_ambos}")
    print(f"  Con genero:               {con_genero}")
    print()
    print("HISTORIAL")
    print(f"  Archivos .m3u:            {len(sets)}")
    print(f"  Sets con {MIN_CANCIONES_SET}+ canciones:     {len(sets_validos)}")
    print(f"  Sets en sabado:           {len(sabados)}")
    print(f"  Canciones tocadas:        {len(rutas_historial)}")
    print(f"  Encontradas en biblioteca:{en_biblioteca} ({_pct(en_biblioteca, len(rutas_historial))})")
    print()
    print("TRANSICIONES UTILES (A -> B, ambas con BPM y clave)")
    print(f"  Todos los sets:           {len(pares)}")
    print(f"  Solo sabados:             {len(pares_sabado)}")
    print()
    print("VEREDICTO")
    print("  " + _veredicto(len(pares)))

    if sets_validos and en_biblioteca < len(rutas_historial):
        print()
        print("Ejemplos de rutas del historial que NO estan en la biblioteca:")
        faltantes = [r for r in rutas_historial if r not in biblioteca]
        for ruta, veces in Counter(faltantes).most_common(5):
            print(f"  {veces}x {ruta}")


def _pct(parte, total):
    return f"{100 * parte / total:.0f}%" if total else "0%"


def _veredicto(n):
    if n >= 1000:
        return "Suficiente para entrenar y evaluar con calma."
    if n >= 300:
        return "Alcanza para un primer modelo. Mas datos mejoran el resultado."
    if n >= 100:
        return "Justo. Se puede probar, pero la evaluacion sera poco estable."
    return "Muy poco. Hay que juntar mas sets antes de entrenar."


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    contar(sys.argv[1], sys.argv[2])

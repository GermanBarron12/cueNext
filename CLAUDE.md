# Siguiente: sugeridor inteligente de canciones para DJ

Proyecto escolar de inteligencia artificial (ITLM, Ingeniería Informática). Autor: German Barrón. Ya fue aprobado por la maestra.

## Objetivo

Sistema para VirtualDJ Pro (Windows) que:
1. Lee la biblioteca de VirtualDJ (BPM, tonalidad, género) y los historiales de sets (`History/*.m3u`).
2. Entrena un modelo con las transiciones A -> B que el propio DJ ha tocado.
3. Detecta automáticamente la canción que suena en VirtualDJ.
4. Muestra las 5 mejores sugerencias en una ventana flotante siempre visible, sin quitar el foco a VirtualDJ.

Alcance: el sistema solo lee qué suena. No controla ni modifica VirtualDJ.

## Reglas de trabajo

- Idioma: español de México. Frases cortas, respuestas al grano.
- Código sin emojis. Comentarios y mensajes de usuario en español.
- Si se pide una decisión, dar una sola recomendación.
- Datos concretos antes que adjetivos. Sin lenguaje de anuncio.
- Entorno: Windows, Python 3.10+. Sin internet durante el set (internet solo para instalar librerías y el plugin).

## Estado actual

Fase 1 hecha: lectura de datos y conteo.
- `camelot.py`: convierte tonalidad a Camelot y revisa compatibilidad (misma clave, +-1, relativa mayor/menor).
- `vdj_lectura.py`: `leer_biblioteca`, `leer_historial`, `transiciones`.
- `contar.py`: cuenta canciones, sets y transiciones útiles. Probado solo con datos falsos.

Primer paso pendiente: correr `contar.py` con los archivos reales y revisar el resultado.
`python contar.py "C:/Users/<usuario>/Documents/VirtualDJ/database.xml" "C:/Users/<usuario>/Documents/VirtualDJ/History"`
Verificar: nombre real del XML (`database.xml` o `VirtualDJ_Database.xml`), porcentaje de canciones del historial que aparecen en la biblioteca (si es bajo, las rutas no coinciden: revisar `normalizar_ruta`), y el formato real de los `.m3u` (las líneas `#EXTVDJ` pueden traer artista y título como respaldo).

## Formatos de VirtualDJ

- Base de datos XML: `<Song FilePath="...">` con hijos `<Tags Author Title Genre>` y `<Scan Bpm Key>`.
- `Scan Bpm` guarda segundos por pulso: BPM = 60 / valor (0.48 -> 125 BPM).
- `Key` viene en notación musical (Am, F#m, C). Se convierte a Camelot.
- Historial: `Documents/VirtualDJ/History/*.m3u`, un archivo por set. Las líneas que no empiezan con `#` son rutas de archivo. Los nombres de archivo suelen incluir la fecha.

## Fases pendientes

### Fase 2: dataset y modelo
- Features por par (A, B): diferencia de BPM, compatibilidad Camelot, mismo género.
- Positivos: pares tocados en secuencia. Negativos: pares aleatorios de la biblioteca (por ejemplo 5 por cada positivo), sin repetir un positivo.
- Modelo principal: `GradientBoostingClassifier` de scikit-learn (n_estimators=100, learning_rate=0.1, max_depth=3). Los datos son tabulares y pocos, por eso se elige sobre una red neuronal.
- Alternativa solo si la maestra exige red neuronal: `MLPClassifier` (capas 16 y 8, ReLU, Adam, early stopping, hasta 200 épocas).
- Evaluación: dejar un set fuera (leave-one-set-out). Métrica: acierto en top 5 (la canción realmente tocada después está entre las 5 sugeridas). Línea base: filtro por reglas (BPM cercano + clave compatible).
- Guardar el modelo con joblib.

### Fase 3: sugerencias
- Dada la canción actual, puntuar todas las canciones de la biblioteca con el modelo y devolver las 5 con mayor probabilidad. Excluir la canción actual y las ya tocadas en el set.

### Fase 4: detección de la canción actual
- Opción principal: plugin Network Control de VirtualDJ (servidor HTTP local en 127.0.0.1). Requiere VirtualDJ 2023 o superior y licencia Pro. Consulta sugerida: `deck master is_audible ? deck master get_artist_title`. Verificar la sintaxis real contra la versión instalada.
- Respaldo: sondear el archivo `.m3u` del set en curso.
- Sondeo cada 1 a 2 segundos.

### Fase 5: ventana flotante
- Python + tkinter. Siempre encima, sin bordes, semitransparente, sin robar el foco.
- Atajo global (librería `keyboard`, por defecto Ctrl+Alt+S, configurable) que cicla: completa -> compacta -> oculta. Al ocultar, aviso de 2 segundos.
- Estados: sugerencias activas, canción nueva (calculando), sin conexión con VirtualDJ (con opción de elegir la canción manualmente).
- Riesgo: VirtualDJ en pantalla completa exclusiva puede tapar la ventana. Probar en modo ventana sin bordes.
- Diseño de referencia: mockup "Mockup: sugeridor de canciones para DJ" (Main, Estados, Minimizar).

### Fase 6: reentrenamiento automático
- Al abrir la app, si hay archivos de historial nuevos (mínimo unas 50 transiciones nuevas), reentrenar y conservar el modelo anterior. No reentrenar durante el set.

## Pendientes de confirmar con el usuario

- Resultado de `contar.py` (canciones, canciones con BPM y clave, sets, transiciones).
- Versión de VirtualDJ (debe ser 2023 o superior para Network Control).
- Si la maestra exige red neuronal.

## Diferenciador frente a otras herramientas

VirtualDJ (LiveFeedback/GeniusDJ), rekordbox (Related Tracks) y djay Pro (Match) sugieren con datos de muchos DJs o con reglas. Siguiente entrena con los sets de un solo DJ y muestra las sugerencias en una ventana flotante aparte.

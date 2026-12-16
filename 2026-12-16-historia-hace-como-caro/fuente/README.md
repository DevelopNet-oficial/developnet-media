# Plantilla "Hacé como ___" — video de un día en la vida con voz en off

Formato aprobado por Mateo el 10/12/2026 para pauta (historias 9:16). Video de referencia: `referencia-final.mp4` (versión v6, 36 s). Publicado también en `../../2026-12-10-historia-hace-como-juli/hace-como-juli.mp4`.

Nace de un anuncio de historia de Dux Software (la competencia), pero con diseño propio. No volver a acercarlo al original: nada de barra "Noche / Mediodía / Noche", nada de diagrama "Tienda → sistema → Local", nada de tarjetas apiladas a la izquierda.

## El concepto

Una dueña o dueño con nombre propio vive un día de su negocio y el sistema resuelve cada momento solo. No se venden funciones, se vende un día tranquilo. El remate es "Hacé como <nombre>".

Estructura en 10 tomas (una frase de voz por toma):

1. **Noche, dormitorio:** le escriben clientes por WhatsApp (tarjetas de mensaje).
2. **Noche:** la IA de DevelopNet contesta con stock y precio, entra el pedido y se aprueba el pago.
3. **Mañana temprano:** el dolor ("es mucho trabajo"), entre cajas.
4. **Abre el local:** todo ya cobrado, facturado y con el stock al día.
5. **Mostrador:** venta y cobro directo al posnet.
6. **Tarde:** llega el proveedor, foto a la factura y la compra queda cargada.
7. **Alerta de stock** del asistente por WhatsApp, con botón "Sí, armalo".
8. **Cierre de caja:** "todo coincide", más un mensaje personal (la mamá pregunta si viene a cenar).
9. **Resumen del día** que manda el asistente (bot + números contando).
10. **Cierre:** "Hacé como <nombre>" + CTA "Respondé esta historia con SISTEMA" + logo.

Siempre hay una pastilla de reloj arriba a la izquierda (logo + aro del día + hora), notificaciones blancas que entran desde la derecha con franja índigo-magenta, y subtítulos en pastilla oscura con palabras clave en rosa.

## Reglas que Mateo ya marcó (no repetir errores)

- **Voz:** Daniela, femenina, acento argentino (Piper `es_AR-daniela-high`). Las otras que probamos (Kokoro, voces neutras) no le gustaron.
- **"DevelopNet" se pronuncia "Divélop Net"**, con I. Ya está en el diccionario `FIX` de `voz/voz_piper.py`.
- **Ritmo:** sin huecos entre frases. Muy lenta = la gente no se engancha; demasiado telegráfica = suena robótica. Lo aprobado: velocidad 1.15 en las tres primeras frases, 1.02 desde la cuarta, respiro de 0,12 s al principio y 0,38 s después.
- **Frases naturales, no telegráficas:** "A la tarde llega el proveedor. Le saca una foto a la factura, y la compra queda cargada sola." funciona; "Llega el proveedor: foto a la factura" no.
- Duración objetivo: 30 a 40 s.
- **Sin emojis.** Colores: índigo #443B69, magenta #871F75, fondo #120e24, sin verde.
- **Zona segura de historia:** nada arriba de 150 px ni abajo de 420 px.
- **Logos:** `assets/logo_color.png` (fondo blanco) y `assets/logo_dark.png` (fondo oscuro) están derivados de un logo extraído de una pieza vieja, porque los PNG originales están en el disco de la Mac (`contenido de marca Palo/`). Si hay acceso a esa carpeta, reemplazarlos por los originales.

## Cómo hacer uno nuevo (otro rubro / otra protagonista)

Rotar rubros: comercio con stock (Juli, hecho), inmobiliaria, gastronomía con catálogo, hotel/apart, constructora, dietética, etc. Cambiar nombre, negocio, escenario y notificaciones; la estructura de 10 tomas se mantiene.

1. Copiar esta carpeta a `AAAA-MM-DD-historia-hace-como-<nombre>/fuente/`.
2. Editar los textos en `voz/lines.json` (10 frases; los dos primeros números de cada entrada se recalculan solos).
3. En `index.html` editar:
   - `CARDS`: textos de las notificaciones de cada toma.
   - Escenario 3D: sección `// ---------- LOCAL ----------` (cartel `NÓMADE`, estanterías, mostrador) y los personajes (`person({...})`).
   - `CAMS` si cambia la ubicación de los muebles.
   - `diagHTML` (resumen del día) y `endHTML` ("HACÉ COMO JULI").
   - `HL`: palabras que van en rosa en los subtítulos.
4. Instalar y generar:

```bash
npm i three@0.170.0                      # una vez, en la carpeta
pip install --break-system-packages piper-tts soundfile playwright
mkdir -p /tmp/voz-models && cd /tmp/voz-models && \
  curl -sL -o d.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-es_AR-daniela-high.tar.bz2 && tar xjf d.tar.bz2
cd <carpeta>
python3 -I voz/voz_rapida.py 1.15 1.02    # genera voz/voz.wav y voz/timeline3.json
python3 sync_timeline.py                  # pasa tiempos y textos a index.html
python3 -m http.server 8765 &             # render.py y snap.py leen de localhost:8765
python3 snap.py /tmp/snaps 3 12 20 30     # mirar 3-4 frames antes del render completo
python3 render.py                         # una parte por toma en parts/ (~3 min con 2 núcleos)
for i in $(seq 0 9); do echo "file 'parts/p0$i.mp4'"; done > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy v.mp4
ffmpeg -i v.mp4 -i voz/voz.wav -map 0:v -map 1:a -c:v copy \
  -af "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,apad" \
  -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
```

Chrome: `render.py` usa `$CHROME` (por defecto `/usr/bin/google-chrome`); en las corridas de la nube puede ser el Chromium de Playwright. WebGL corre por software (`--use-angle=swiftshader`).

## Cómo funciona por dentro

- `index.html`: escena 3D isométrica en three.js + capa HTML (reloj, tarjetas, subtítulos, resumen, cierre). `renderAt(t)` pinta el instante exacto; no hay animación en tiempo real.
- Las animaciones están escritas sobre una línea de tiempo "vieja" de 51 s (`SHOTS`). `renderAt` estira o comprime cada toma para que dure lo que dura su frase de voz (`NEWSHOTS`). Por eso cambiar los textos no rompe la animación.
- `voz/voz_rapida.py` genera cada frase, mide cuánto dura y arma la línea de tiempo de tomas a partir de eso.

# Preguntas frecuentes sobre Whisp

## Primeros pasos

### ¿Dónde puedo ver una demostración?

Hay un breve video de demostración en YouTube: [Open Foris Whisp - Demo](https://youtu.be/S_FGZk9ovrc)

### ¿Whisp es gratuito y necesito un acuerdo formal con la FAO?

Sí. Whisp es gratuito y de código abierto, incluidos la aplicación y la API de Whisp y el complemento de QGIS. Whisp se publica bajo la [Licencia MIT](./legal/license), que permite el uso comercial. El uso de la API se rige por nuestras [Condiciones de uso](./legal/terms-of-service). Se agradece el reconocimiento a Whisp, pero la licencia no lo exige actualmente; esto podría cambiar en el futuro.

Las capas de datos utilizadas en el análisis pueden proceder de proveedores externos, cada uno con sus propias condiciones. Se enumeran, con sus fuentes, en la [descripción de las capas](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md); consulte las condiciones de cada proveedor sobre el uso comercial y la atribución.

Por lo general, su organización **no necesita un acuerdo formal** con la FAO para integrar Whisp.

Whisp está diseñado como parte de una **infraestructura pública digital** para ser altamente interoperable, de modo que cualquier usuario pueda llamar a su API desde su propio software.

Si las políticas internas de su organización exigen un documento formal específico, póngase en contacto con el equipo de Whisp a través del [formulario](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) para hablar de sus necesidades.

### ¿Necesito una cuenta de Google Earth Engine (GEE)?

No, **no se necesita** una cuenta de GEE para usar la aplicación y la API de Whisp ni el complemento de QGIS. Sin embargo, deberá usar sus propias credenciales de GEE si ejecuta análisis con los [notebooks de Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks).

Si tiene una cuenta de GEE, incluso una comercial, puede hacer que la API de Whisp ejecute sus análisis en ella enviando sus credenciales de GEE en los encabezados de la solicitud. Consulte la [documentación de la API](/api/docs) para más detalles.

### ¿Qué ventajas tiene Whisp frente a otras herramientas?

Whisp es gratuito y de código abierto. Combina varios conjuntos de datos en lugar de depender de una sola fuente, con un enfoque de «convergencia de evidencias» para evaluar el riesgo de incumplimiento. La metodología, el código (disponible en GitHub) y los conjuntos de datos de entrada son transparentes y públicos. Los usuarios pueden adaptar la API de Whisp a sus necesidades y contribuir con mejoras. Whisp también apoya la colaboración con los países para integrar conjuntos de datos nacionales.

## Entrada y procesamiento de datos

### ¿Qué tipos de geometrías puede procesar Whisp? ¿Qué formato se requiere?

Whisp acepta geometrías de polígonos y puntos en formato GeoJSON o WKT, o como GeoID. La aplicación web también permite dibujar geometrías y acepta WKT en un archivo `.txt`.

### ¿Se admiten entidades multiparte en los datos de entrada?

Las entidades MultiPoint se dividen en una fila por punto. Un MultiPolygon se analiza como una sola parcela (una fila), pero cada una de sus partes cuenta para el límite de geometrías.

Para evitar resultados inesperados, recomendamos dividir las entidades multiparte en partes simples antes de usar Whisp. Herramientas como GeoRoots pueden ayudarle a preparar y limpiar sus datos: [https://georoots.eu/](https://georoots.eu/)

### ¿Qué proyección deben usar mis datos de entrada?

La aplicación web y la API solo aceptan EPSG:4326 y rechazan otros sistemas de coordenadas, así que convierta sus datos a EPSG:4326 antes de subirlos. El paquete de Python reproyecta los archivos que declaran otro sistema de coordenadas.

### ¿Puedo conservar los atributos de mis datos de entrada (p. ej., columnas o propiedades) en los resultados?

La conservación de los atributos de entrada en la API está en desarrollo. Mientras tanto, esta función está disponible en el complemento de QGIS.

Nota: si hay entidades MultiPoint, los identificadores únicos de su entrada pueden dejar de ser únicos tras el procesamiento.

### ¿Cuáles son los límites de uso de la API de Whisp?

Whisp aplica límites de capacidad para garantizar un acceso rápido y equitativo a todos los usuarios:

- Cada cuenta puede ejecutar un número limitado de análisis a la vez.
- Cada clave de API puede enviar un número limitado de solicitudes por minuto.
- El número de geometrías por solicitud y los tiempos límite difieren entre el modo síncrono (`async=false`) y el asíncrono (`async=true`).
- El tamaño de la solicitud y la superficie de las parcelas también están limitados.
- Los valores actuales se publican en [/api/config](/api/config).

*Nota: si usa los notebooks de Python de Whisp con su propia cuenta de Google Earth Engine, no se aplican límites fijos de geometrías.*

### ¿Cómo proceso conjuntos de datos que superan el límite de geometrías por solicitud?

Puede dividir los conjuntos de datos grandes en partes más pequeñas, cada una dentro del límite de geometrías indicado en [/api/config](/api/config), y enviarlas una tras otra con la aplicación web de Whisp o con un cliente de API como Postman.

Para conjuntos de datos muy grandes que se procesan con regularidad, recomendamos contactar con el equipo de Whisp para estudiar opciones, como la incorporación asistida a los [notebooks de Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks), que no tienen un límite fijo de geometrías y funcionan con sus propias credenciales de Google Earth Engine.

### ¿Por qué mi análisis tarda más y cómo puedo acelerarlo?

En las horas de mayor demanda, las colas públicas compartidas pueden ralentizar el procesamiento. Puede evitar la cola compartida enviando sus credenciales de Google Earth Engine en los encabezados de la solicitud, de modo que su análisis vaya a una cola menos congestionada (detalles en la [documentación de la API](/api/docs)).

### ¿Cómo garantiza Whisp resultados fiables cuando las capas de entrada tienen resoluciones distintas?

Whisp muestrea todas las capas a una resolución de 10 m, la de los conjuntos de datos más finos de la pila (píxeles de 10 m × 10 m). Esto se hace sobre la marcha en el paso de estadísticas zonales en GEE, fijando el parámetro scale en 10 en reduceRegions. Las capas de menor resolución (p. ej., Hansen, de 30 m) se leen en cada punto de muestreo de 10 m, por lo que sus valores de píxel se repiten en las celdas correspondientes.

Por supuesto, habrá pequeñas diferencias respecto al uso de cada capa en su resolución nativa, pero suelen ser insignificantes (<1 %). Es un compromiso a favor de la velocidad y el rendimiento. Nos encantará recibir sus comentarios si este enfoque no es aceptable para su caso de uso.

## Integración y personalización

### ¿Puedo usar Whisp en otro software SIG?

Whisp puede usarse directamente en QGIS mediante su [complemento de QGIS](https://github.com/forestdatapartnership/whisp-plugin). También puede importar los resultados como GeoJSON, como puntos a partir de los centroides o como parcelas a partir de los atributos de geometría de la salida.

### ¿Cómo puedo modificar el código de Whisp?

El código de Whisp es abierto y todos sus componentes pueden modificarse. Sus repositorios figuran en el apartado GitHub de la sección Recursos.

### ¿Puedo añadir mis propios datos a Whisp?

Sí. Puede solicitar la inclusión de nuevos conjuntos de datos o integrar sus propios datos con los notebooks de Python. Encontrará más información en la documentación de GitHub («adding data to Whisp») [aquí](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_add_data).

### ¿Cómo podemos adaptar el árbol de decisión de Whisp?

Puede personalizar los conjuntos de datos de origen y el árbol de decisión con los [notebooks de Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks). También puede implementar su propio árbol de decisión con hojas de Excel sencillas a partir de las estadísticas zonales de Whisp. Envíe sus sugerencias de mejora a través de las [issues de GitHub](https://github.com/forestdatapartnership/whisp/issues).

### ¿Cómo integro Whisp en mi herramienta? (API)

Whisp ofrece una API REST que acepta geometrías en formato GeoJSON, WKT o GeoID y devuelve indicadores de riesgo por entidad. La documentación interactiva completa de la API está disponible en [/api/docs](/api/docs).

Para empezar:

- Obtenga una clave de API: inicie sesión, abra **Claves de API** en el menú de usuario y pulse **Regenerar** (o **Generar clave** si aún no tiene ninguna). Cópiela de inmediato, ya que solo se muestra una vez, e inclúyala como `X-API-KEY` en el encabezado de cada solicitud
- Elija el formato de entrada: envíe geometrías como FeatureCollection de GeoJSON mediante `POST /api/submit/geojson`, como cadena WKT mediante `POST /api/submit/wkt` o como GeoID mediante `POST /api/submit/geo-ids`
- Elija el modo de procesamiento: establezca `async=true` en analysisOptions para el procesamiento en segundo plano (recomendado para lotes grandes y cargas de trabajo de producción) o `async=false` para obtener una respuesta inmediata
- Consulte los resultados: en las solicitudes asíncronas, use el token y la statusUrl devueltos en la respuesta para comprobar el progreso mediante `GET /api/status/{token}` hasta que el estado sea analysis_completed

Se aplican límites de solicitudes predeterminados por clave de API; contacte con el equipo de Whisp si su caso de uso requiere límites más altos. El código fuente es abierto y puede alojarse en sus propios servidores con sus propias credenciales de Google Earth Engine.

### ¿Puedo vincular Whisp con datos catastrales?

Sí, de forma indirecta. Whisp no se conecta directamente a los sistemas catastrales, pero puede vincular sus datos catastrales a los resultados de Whisp mediante el campo `externalIdColumn` de analysisOptions, que indica la propiedad de su GeoJSON que contiene el identificador de la parcela catastral. Whisp incluirá ese identificador en los resultados, de modo que podrá unir directamente el resultado del análisis de riesgo con sus registros catastrales.

### ¿Puedo usar imágenes de dron de alta resolución o mapas locales de tenencia de la tierra como capa personalizada en mi evaluación de riesgo?

Sí. Puede incluir capas espaciales personalizadas (imágenes de dron, mapas de tenencia de la tierra o cualquier otro conjunto de datos ráster) junto con la pila de Whisp y modificar los árboles de decisión en los notebooks para obtener un análisis de riesgo personalizado. La capa debe subirse a GEE como recurso de imagen GeoTIFF y tener formato binario (valores de píxel 0 o 1, donde 1 indica la presencia del elemento). También necesitará un proyecto de GEE Cloud (registrado para uso comercial si se destina al cumplimiento de normativas comerciales) y algo de experiencia con Python y GEE.

Estamos ampliando esta flexibilidad a la aplicación web y a la API para reducir las barreras en el futuro.

### ¿Hay alguna forma de saber si los resultados de Whisp proceden del análisis estándar de la FAO o de una versión modificada de su código, al tratarse de una solución de código abierto?

Actualmente, la única forma de ejecutar un análisis de Whisp modificado es a través de los notebooks, y la salida no incluye ningún indicador que diga si se usó un análisis estándar o personalizado. A medida que la posibilidad de modificación se extienda a la aplicación web y a la API, queremos añadir una columna indicadora (o similar) para que la salida muestre si el análisis es estándar o personalizado. No es posible descartar que alguien manipule los resultados, al menos no en los formatos de datos abiertos y ampliamente utilizados en Whisp. No obstante, si un tercero verificara los resultados, podría volver a ejecutar un análisis estándar y comprobar si coinciden.

## Seguridad y privacidad de los datos

### ¿Están seguros mis datos?

Sí. Whisp usa el inicio de sesión único (SSO) de la FAO, de modo que Whisp nunca almacena su contraseña de SSO. Los tokens JWT se guardan en cookies HttpOnly, Secure y SameSite=Strict, la API aplica límites de solicitudes y no se usan cookies de seguimiento ni de publicidad.

Las geometrías se guardan temporalmente en el sistema de archivos del servidor, pero no se conservan de forma permanente. Los archivos temporales se eliminan automáticamente, conforme al [Aviso de protección de datos y privacidad](https://www.fao.org/contact-us/data-protection-and-privacy/es/) de la FAO, y se nombran con un identificador aleatorio (UUID). A Google Earth Engine (GEE) solo se envían las coordenadas de las geometrías y parámetros técnicos (p. ej., nationalCodes, unitType), nunca identificadores de usuario, correos electrónicos, direcciones IP ni claves de API. GEE actúa únicamente como motor de cálculo y no almacena ningún dato personal de los usuarios de WHISP. El análisis geoespacial se ejecuta íntegramente en el servidor, y la interfaz no se comunica directamente con Google Earth Engine (GEE). Su navegador carga los fondos de mapa directamente desde Google, CARTO y OpenStreetMap, que reciben su dirección IP y la zona del mapa que consulta. Para más información, consulte [Separación de datos de GEE](./legal/gee-data-separation).

### ¿Se registran de algún modo mis llamadas a la API?

Sí, pero solo se registran metadatos operativos. Cada solicitud crea un registro de trabajo con:

- Tipo de solicitud (`ui` o `api`)
- Su cuenta y la clave de API utilizada
- Dirección IP
- Versión de la API y punto de conexión
- Opciones de análisis
- Número de entidades, superficies y número de vértices, estado del procesamiento y mensajes de error
- Marcas de tiempo

Sus geometrías no se registran en la base de datos. Las direcciones IP se anonimizan automáticamente (se borran) tras un periodo de conservación configurable, conforme al [Aviso de protección de datos y privacidad](https://www.fao.org/contact-us/data-protection-and-privacy/es/) de la FAO. Los registros de la aplicación guardan las solicitudes fallidas (dirección IP, método, ruta y código de estado) y cada análisis con los identificadores del trabajo, de la cuenta y de la clave de API, con fines de depuración y seguridad, y se conservan durante un periodo limitado.

## Resultados, conjuntos de datos y evaluación de riesgos

### ¿Dónde encuentro las columnas de salida y los conjuntos de datos usados en el análisis?

Las columnas de salida, sus conjuntos de datos de origen y los campos que usan los árboles de decisión de riesgo se describen campo por campo en [campos de resultados](./docs/reference/result-fields). Las descripciones de los conjuntos de datos y los pasos de preprocesamiento están en la [descripción de las capas](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md), que también enumera los conjuntos de datos de la configuración predeterminada. En la aplicación de Whisp, abra **Seleccionar campos** y elija **Solo riesgo** para mostrar únicamente los campos que usan los árboles de decisión.

### ¿Cómo interpreto el archivo CSV de salida (p. ej., los riesgos pcrop, acrop y timber)?

El [archivo README](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_datasets) de GitHub ofrece orientación para interpretar los campos de salida y las clasificaciones de riesgo.

### ¿Necesito una licencia para usar Power BI o Tableau?

**No, no necesita una licencia; ambos ofrecen versiones gratuitas, pero con distintas restricciones en cuanto a la privacidad de los datos y la posibilidad de compartirlos:**

- **Power BI:** el software se puede descargar y usar gratis; puede crear informes y paneles y compartir el archivo de Power BI con cualquier persona. Sin embargo, necesita una licencia de pago para compartir informes interactivos en línea de forma segura o pública, o a través de SharePoint, por ejemplo.
- **Tableau Public:** el software se puede descargar y usar gratis, en línea o localmente en su equipo, pero está diseñado para publicar automáticamente su trabajo en línea, de modo que cualquiera puede ver su panel. Aunque puede impedir la descarga de los datos sin procesar, la visualización es pública. Para mantener sus datos privados, debe comprar una licencia.
- **Tableau Desktop Free Edition:** el software se puede descargar y usar gratis, y puede crear visualizaciones ilimitadas en su equipo local, sin poder compartirlas.

**Resumen:** para datos privados, use Power BI gratuito o Tableau Desktop Free Edition de forma local. Para datos públicos o para compartir en línea, use Tableau Public o una suscripción de pago de Power BI.

### ¿Cambiarán con el tiempo los resultados de la evaluación de riesgo a medida que se actualicen los conjuntos de datos en Whisp?

Sí. Los resultados pueden cambiar a medida que se actualizan o mejoran los conjuntos de datos subyacentes. Esto ayuda a que las evaluaciones se mantengan lo más precisas y actualizadas posible.

### ¿Qué es Whisp Map?

Whisp Map es la interfaz de mapa web interactivo de Open Foris Whisp. Permite visualizar, explorar y analizar información a nivel de parcela y resultados de la evaluación de riesgo directamente en un mapa, con múltiples conjuntos de datos geoespaciales sobre bosques, uso de la tierra, productos básicos y deforestación. [Acceder a Whisp Map](https://whisp.earthmap.org/?map=%7B%22center%22%3A%7B%22lat%22%3A7%2C%22lng%22%3A4%7D%2C%22zoom%22%3A3%2C%22mapType%22%3A%22satellite%22%7D)

### ¿Hay alguna forma de explicar las clasificaciones de riesgo de Whisp, como «riesgo alto», a los agricultores sobre el terreno?

Sí. Whisp Map ya incluye una función beta de explicación asistida por IA, diseñada para ayudar a los usuarios a entender mejor las clasificaciones de riesgo en un lenguaje sencillo y accesible. La solución se sigue desarrollando para ofrecer explicaciones contextuales más claras de los riesgos identificados y de los conjuntos de datos que contribuyen a la evaluación.

### ¿Hay resultados de la evaluación de riesgo por producto básico?

| Columna de evaluación de riesgo | Producto básico | Descripción |
|---|---|---|
| `risk_pcrop` | Café, cacao, caucho, palma aceitera | Riesgo de deforestación por cultivos perennes |
| `risk_acrop` | Soja | Riesgo de deforestación por cultivos anuales |
| `risk_cattle` | Ganado bovino | Riesgo de deforestación causada por el ganado bovino (próximamente) |
| `risk_timber` | Madera | Riesgo de deforestación y degradación asociado a la madera |

Puede analizar varios productos básicos a la vez y luego seleccionar la columna de riesgo de cada uno, o filtrar los resultados por producto básico según sea necesario.

### ¿Cuál es exactamente la diferencia entre un resultado de «riesgo alto» y uno de «se necesita más información» en el panel?

En resumen, la diferencia es la evidencia de pérdida de cobertura arbórea después de 2020. La versión larga aporta algo de contexto:

**«Riesgo alto»** significa que hay evidencia de pérdida de cobertura arbórea en la parcela después de finales de 2020, compatible con deforestación según normativas como el EUDR.

Una parcela llega a **«riesgo bajo»** por una de tres vías: no había cobertura arbórea a finales de 2020, un conjunto de datos de productos básicos detecta producción agrícola a finales de 2020 o (solo para PCrop) una perturbación anterior a 2020 sugiere que la plantación se estableció antes de la fecha límite.

**«Se necesita más información»** es lo que queda cuando no se cumple ninguna de esas condiciones: hay cobertura arbórea, no se detecta ningún producto básico y no hay perturbaciones ni antes ni después de 2020. La parcela podría ser un sistema agroforestal legítimo (reconocido como no forestal en el EUDR, por ejemplo), bosque natural o un desmonte no detectado. Es una solicitud de evidencias, no un rechazo.

### ¿Cómo puedo mejorar la convergencia de evidencias de Whisp?

Estamos abiertos a sugerencias, incluidos conjuntos de datos útiles que añadir o formas de mejorar los árboles de decisión. Los árboles de decisión y los indicadores de riesgo señalan dónde la evidencia puede sugerir riesgo, pero hay muchas formas de interpretarla. En este sentido, la tabla de estadísticas zonales de cada conjunto de datos es en sí misma un recurso importante: si se entiende bien, un usuario puede construir su propio análisis de riesgo y sus propias evidencias de cumplimiento.

### ¿Podemos auditar nuestras propias zonas de abastecimiento con datos públicos y verificables?

Sí. El análisis de Whisp se basa íntegramente en conjuntos de datos públicos (p. ej., JRC TMF, Hansen Global Forest Change, alertas RADD, mapas de productos básicos de FDaP), y el código de procesamiento es abierto. Cualquiera que tenga las geometrías de las parcelas de entrada puede volver a ejecutar el mismo análisis y reproducir los resultados. La lista de conjuntos de datos subyacentes está [aquí](./docs/reference/result-fields), de modo que un tercero que audite el abastecimiento puede verificar cada resultado con la misma base de evidencias.

### ¿Qué definición de bosque aplica el análisis de Whisp?

Whisp aplica la definición de bosque de la [FAO](https://www.fao.org/4/y1997e/y1997e1m.htm#:~:text=Forest%20includes%20natural%20forests%20and,trees%20planted%20in%20agroforestry%20systems.), tal como se usa en el Reglamento de la UE relativo a la deforestación (EUDR):

- Superficie mínima: 0,5 hectáreas
- Altura de los árboles: al menos 5 metros en la madurez
- Cubierta de copas: más del 10 % de la superficie (o un nivel de existencias equivalente)

Esta definición es coherente con la que se usa en la capa forestal mundial EUFO del JRC.

### ¿Por qué usamos los conjuntos de datos que tenemos? ¿Quién decidió incluirlos?

Whisp pretende incluir cualquier conjunto de datos mundial o regional que cubra periodos, zonas y resoluciones pertinentes y que sea útil para evaluar el riesgo de deforestación o el relacionado con los productos básicos. Los usuarios pueden solicitar conjuntos de datos abriendo una issue aquí: [Issues · forestdatapartnership/whisp · GitHub](https://github.com/forestdatapartnership/whisp/issues).

También pueden añadirse conjuntos de datos nacionales mediante el diálogo con los países y los socios nacionales, cuando complementan las capas mundiales.

En cuanto a qué conjuntos de datos se usan activamente, algunos se mantienen en las tablas de salida por transparencia o para nuevos análisis, aunque no se usen en los árboles de decisión de riesgo predeterminados. Puede deberse a que mostraron un alto error de comisión (es decir, podían generar falsos positivos) o a que se concibieron principalmente como capas de contexto. La inclusión de conjuntos de datos, sobre todo en los árboles de decisión de riesgo, la decide el equipo de Whisp, y trabajamos activamente para que el proceso sea más transparente.

### ¿Qué precisión tienen las capas de productos básicos de Whisp?

La precisión depende de la fuente original de los datos. Los usuarios deben consultar la lista de datos y los metadatos asociados para ver si los productos de datos se han validado de forma sistemática.

## Cumplimiento de las normativas sobre productos libres de deforestación, gobernanza y soporte

### ¿Puedo usar el informe de Whisp como certificado de una cadena de suministro libre de deforestación?

Puede usar Whisp como apoyo para sus informes de diligencia debida, pero no implica ninguna certificación. El cumplimiento del EUDR es responsabilidad exclusiva de las autoridades competentes de los Estados miembros de la UE.

### ¿Cuenta Whisp con el respaldo de la Comisión Europea?

Whisp se menciona como una de las herramientas que pueden usarse para apoyar la diligencia debida, en concreto en la pregunta 9.10.6 (página 92) de la 5.ª versión de las [preguntas frecuentes sobre la aplicación del EUDR](https://environment.ec.europa.eu/publications/faq-eudr-implementation_en), como ejemplo de cómo pueden usarse los sistemas de información geográfica para cruzar datos de puntos o polígonos con información espacialmente explícita de mapas.

### ¿A quién puedo contactar si aparece un mensaje de error?

No dude en ponerse en contacto con nosotros directamente a través del [formulario de contacto](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) o en informar de problemas en la [página de issues de GitHub](https://github.com/forestdatapartnership/whisp-app/issues).

## Recursos

**GitHub**

- [API de Whisp](https://github.com/forestdatapartnership/whisp-app)
- [Biblioteca de Whisp](https://github.com/forestdatapartnership/whisp)
- [Complemento de QGIS de Whisp](https://github.com/forestdatapartnership/whisp-plugin)

**Manuales y guías**

- [Demostración de Whisp: 28.º INA Lunchbreak, 2024](https://www.nachhaltige-agrarlieferketten.org/en/events/ina-lunchbreak-on-supply-chain-due-diligence-act-part-28)

**Materiales y recursos**

- [Towards a digital public infrastructure for deforestation-related trade regulations](https://www.youtube.com/watch?v=qz-1ni7mE2E)
- [Vers une infrastructure publique numérique pour régulations commerciales liées à la déforestation](https://www.youtube.com/watch?v=xuKSsIjqVGY)
- [Hacia una infraestructura pública digital para las regulaciones relacionadas con la deforestación](https://www.youtube.com/watch?v=1vflHCm8fLQ)
- [Sitio de la FAO: Forest Monitoring for Transparent Supply Chains](https://www.fao.org/transparent-supply-chains/en)
- [Towards a digital public infrastructure for deforestation-related trade regulations](https://openknowledge.fao.org/items/e9284dc7-4b19-4f9c-b3e1-e6c142585865)

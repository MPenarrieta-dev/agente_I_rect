Sistema Experto de Diagnóstico para Rectificadora de Motores

Proyecto Integrador de Cátedra — Inteligencia Artificial 

Universidad Tecnológica Boliviana (UTB)

Autor: Manuel Peñarrieta

1. Descripción General

Este proyecto implementa un Sistema Experto basado en reglas de producción (IF-THEN) orientado al diagnóstico mecánico y a la orientación de trabajos de rectificación de motores (gasolina, diésel y GNV) en las áreas de bloque, culata y cigüeñal, además de consultas técnicas y un glosario especializado.

El núcleo del sistema utiliza un motor de inferencia por encadenamiento hacia adelante (forward chaining) con resolución de conflictos (por prioridad y especificidad de condiciones) y registro de rastro de ejecución (trace), accesible desde una Interfaz de Línea de Comandos (CLI) con entrevista guiada paso a paso y consulta rápida.

2. Arquitectura del Sistema

Archivo Principal (agente_motores.py): Contiene la memoria de trabajo, la base de conocimiento, el motor de inferencia y la interfaz de línea de comandos.

Memoria de trabajo / Hechos: Representa síntomas observados, tipo de combustible, resultados de pruebas (como prueba húmeda o presión de aceite) y hechos intermedios inferidos durante la ejecución.

Base de Conocimiento de Reglas (REGLAS): Conjunto de 22 reglas IF-THEN (R01 a R22) con prioridad, condiciones lógicas, hechos inferidos y diagnósticos técnicos asociados a piezas de rectificadora.

Motor de Inferencia (inferir()): Evalúa iterativamente las reglas cuyas condiciones se cumplen, selecciona la ganadora según prioridad y número de condiciones, actualiza la memoria de trabajo y registra cada paso en el trace.

Interfaz de Línea de Comandos (CLI): Permite ejecutar el diagnóstico guiado (diagnosticar), consultar casos por componente (bloque, culata, ciguenal, general, casos, caso N), revisar términos (glosario) y validar entradas ante errores de escritura.

3. Requisitos e Instalación

Python 3.8 o superior (el núcleo del sistema experto y la CLI funcionan con la biblioteca estándar de Python, sin dependencias externas obligatorias).

Para clonar el repositorio y ejecutar el programa en consola (cmd / PowerShell / terminal):

git clone https://github.com/usuario/sistema-experto-rectificadora.git
cd sistema-experto-rectificadora
python agente_motores.py


(Nota: reemplaza la URL anterior por el enlace de tu repositorio en GitHub al subir los archivos).

4. Comandos y Modo de Uso

Al iniciar python agente_motores.py, puedes utilizar los siguientes comandos:

diagnosticar — Inicia la entrevista guiada con preguntas concretas y ejecuta el motor de inferencia con rastro (trace).

casos — Lista todos los casos técnicos disponibles agrupados por pieza.

bloque / culata / ciguenal / general — Filtra los casos correspondientes a esa categoría.

caso N — Muestra el detalle completo del caso número N.

glosario o glosario <termino> — Lista los términos técnicos o explica uno en particular.

ayuda — Muestra el menú de comandos disponibles.

salir — Finaliza la ejecución del programa.

También puedes escribir directamente palabras clave o síntomas (por ejemplo: "humo azul", "golpeteo", "sin compresion").

5. Ejemplo de Ejecución y Rastro (trace)

Al ejecutar python agente_motores.py, escribir diagnosticar e indicar:

Síntoma principal: Humo azul o consumo elevado de aceite

Combustible: Gasolina

Prueba húmeda: Sí (si)

Baja presión de aceite: No (no)

El motor realiza encadenamiento hacia adelante disparando reglas como:

R01 (Prioridad 90): Detecta desgaste de anillos/cilindros con prueba húmeda positiva e infiere origen_aceite="anillos_cilindro" y requiere_rectificar_bloque=True.

R18 (Prioridad 79): Planifica el rectificado a sobremedida, bruñido y verificación de holgura pistón-cilindro.

Cada ciclo queda documentado automáticamente en el bloque RASTRO DE EJECUCIÓN (TRACE) al finalizar el diagnóstico.

Nota técnica: Las tolerancias dimensionales, holguras, submedidas/sobremedidas y pares de apriete (torques) deben verificarse siempre en el manual del fabricante del motor.
# -*- coding: utf-8 -*-
"""
Sistema Experto de Diagnóstico para Rectificadora de Motores.
Uso en cmd:   python agente_motores.py

Comandos principales:
  diagnosticar              -> entrevista guiada paso a paso con motor de inferencia
  casos                     -> lista los casos por pieza (bloque, culata, cigueñal, general)
  bloque / culata / ciguenal / general -> filtra casos por pieza
  caso N                    -> muestra el caso número N completo
  glosario [termino]        -> consulta términos técnicos de rectificadora
  ayuda                     -> muestra todos los comandos
  salir                     -> finaliza el programa
"""

import sys
import unicodedata

# ---------------------------------------------------------------------------
# 1. BASE DE CONOCIMIENTO DE CASOS (PARA CONSULTA RÁPIDA Y GLOSARIO)
# ---------------------------------------------------------------------------
KB = [
    {
        "id": "compresion",
        "c": "general",
        "t": "Sin compresión en el cilindro",
        "k": ["compresion", "no comprime", "baja compresion", "perdida de compresion", "presion de cilindro", "sin compresion"],
        "a": "## Causas posibles\n- **Válvulas fuera de reglaje** o quemadas/mal asentadas.\n- **Anillos de pistón** gastados, pegados o rotos.\n- **Cilindro** desgastado, ovalado o rayado.\n- **Empaquetadura de culata** quemada o **culata** alabeada/agrietada.\n## Cómo comprobarlo\n1. Prueba de compresión en seco y prueba húmeda (aceite en cilindro).\n2. Prueba de fugas de aire (admisión, escape, radiador o cárter).\n3. Revisar holgura de válvulas y sincronización de distribución.\n## Solución habitual\nReglaje o rectificado de válvulas/asientos, cambio de anillos, rectificado/bruñido de cilindros a sobremedida o planeado de culata según manual."
    },
    {
        "id": "humoazul",
        "c": "bloque",
        "t": "Humo azul o consumo de aceite",
        "k": ["humo azul", "humo azulado", "consume aceite", "gasta aceite", "quema aceite", "consumo de aceite"],
        "a": "## Causas posibles\n- **Anillos o cilindros desgastados** (sube aceite a cámara de combustión).\n- **Retenes o guías de válvula** desgastados (baja aceite por vástago).\n- **Válvula PCV / respiradero obstruido** o fuga en turbo.\n## Cómo comprobarlo\n1. Prueba de compresión seca y húmeda.\n2. Observar soplado en cárter y humo al arrancar o acelerar.\n## Solución habitual\nGuías/retenes y rectificado de asientos en culata; o rectificado de cilindros con pistones y anillos sobremedida según tolerancia del fabricante."
    },
    {
        "id": "humoblanco",
        "c": "culata",
        "t": "Humo blanco o refrigerante en el aceite",
        "k": ["humo blanco", "refrigerante", "agua en el aceite", "aceite lechoso", "mayonesa", "se baja el agua", "pierde agua"],
        "a": "## Causas posibles\n- **Empaquetadura de culata** quemada o **culata** alabeada/fisurada.\n- **Fisura en bloque** o camisa húmeda.\n## Cómo comprobarlo\n1. Prueba de presión del sistema de enfriamiento y gases en radiador.\n2. Inspección de aceite (color lechoso) y planeado de culata con regla y galgas.\n## Solución habitual\nPlaneado de culata, prueba hidráulica/tintes, empaquetadura nueva y corrección de la causa de recalentamiento."
    },
    {
        "id": "golpeteo",
        "c": "ciguenal",
        "t": "Golpeteo o ruidos metálicos",
        "k": ["golpeteo", "cascabeleo", "ruido", "golpea", "toc toc", "biela", "metalico", "cojinetes", "tiqueteo"],
        "a": "## Causas posibles\n- **Cojinetes de biela o bancada** desgastados/fundidos.\n- **Holgura excesiva** en válvulas, taqués o pistones.\n- Detonación o puesta a punto incorrecta.\n## Cómo comprobarlo\n1. Diagnóstico acústico con estetoscopio y prueba de presión de aceite.\n2. Medición de muñones con micrómetro y holgura con plastigage.\n## Solución habitual\nRectificado de cigüeñal a submedida con cojinetes nuevos, limpieza de conductos y ajuste de holguras/reglaje según manual."
    },
    {
        "id": "calor",
        "c": "general",
        "t": "Sobrecalentamiento",
        "k": ["recalienta", "sobrecalienta", "sobrecalentamiento", "temperatura alta", "hierve", "se calienta"],
        "a": "## Causas posibles\n- Termostato, bomba de agua, ventilador, radiador obstruido o falta de refrigerante.\n- Paso de gases por empaquetadura o deformación de culata.\n## Cómo comprobarlo\n1. Revisar circuito de refrigeración, termostato y electroventilador.\n2. Verificar alabeo de culata y ausencia de gases en refrigerante.\n## Solución habitual\nCorregir el sistema de enfriamiento y verificar/planear culata si hubo recalentamiento severo."
    },
    {
        "id": "aceite",
        "c": "ciguenal",
        "t": "Baja presión de aceite",
        "k": ["presion de aceite", "luz de aceite", "testigo de aceite", "poca presion", "baja presion"],
        "a": "## Causas posibles\n- Nivel o viscosidad inadecuada, colador obstruido o bomba desgastada.\n- Excesiva holgura en cojinetes de bancada y biela.\n## Cómo comprobarlo\n1. Medir presión con manómetro en frío y caliente.\n2. Medir holgura de cojinetes con plastigage y revisar muñones.\n## Solución habitual\nRectificado de cigüeñal, cambio de cojinetes/bomba y limpieza profunda de venas de lubricación."
    },
    {
        "id": "gnv",
        "c": "culata",
        "t": "Motor a GNV: válvulas y asientos quemados",
        "k": ["gnv", "gas natural", "gas vehicular", "valvulas quemadas por gas", "asientos hundidos"],
        "a": "## Causas posibles\n- Menor lubricación y mayor temperatura en válvulas de escape al operar con GNV.\n- Holgura de válvulas insuficiente o mezcla/avance mal calibrados.\n## Cómo comprobarlo\n1. Prueba de compresión y revisión periódica de holgura de válvulas.\n2. Inspección visual de asientos hundidos y bordes de válvulas.\n## Solución habitual\nCambio/rectificado de asientos y válvulas con materiales resistentes a GNV, reglaje preciso y calibración del sistema de gas."
    },
    {
        "id": "rodaje",
        "c": "general",
        "t": "Rodaje después de rectificar el motor",
        "k": ["rodaje", "rodar el motor", "asentar anillos", "despues de rectificar", "motor rectificado"],
        "a": "## Recomendaciones clave\n1. Cebar lubricación y verificar presión de aceite antes del arranque inicial.\n2. Evitar cargas pesadas, RPM sostenidas altas o ralentí prolongado en los primeros kilómetros.\n3. Realizar cambio de aceite/filtro y control de reapriete según manual del fabricante."
    }
]

CATEGORIAS = [
    ("bloque", "BLOQUE  (cilindros, pistones, anillos, camisas)"),
    ("culata", "CULATA  (válvulas, asientos, guías, árbol de levas, empaquetadura)"),
    ("ciguenal", "CIGÜEÑAL  (muñones, cojinetes, retenes, balanceo)"),
    ("general", "GENERAL  (síntomas transversales y post-rectificación)"),
]
_ORDEN = [c for c, _ in CATEGORIAS]
KB.sort(key=lambda e: _ORDEN.index(e["c"]))
for _i, _e in enumerate(KB, 1):
    _e["n"] = _i

GLOSARIO = {
    "sobremedida": "Aumento del diámetro del cilindro al rectificar (ej. 0,25 / 0,50 / 0,75 / 1,00 mm según manual) para pistones y anillos mayores.",
    "submedida": "Reducción del diámetro de muñones del cigüeñal al rectificar (ej. 0,25 / 0,50 / 0,75 mm) para cojinetes de mayor espesor.",
    "brunido": "Acabado final del cilindro con rayado cruzado para retener aceite y asentar anillos.",
    "ovalidad": "Diferencia de diámetro en un mismo plano transversal del cilindro o muñón.",
    "conicidad": "Diferencia de diámetro entre distintos niveles longitudinales del cilindro o muñón.",
    "alabeo": "Deformación de planitud en culata/bloque o curvatura de un eje como cigüeñal o árbol de levas.",
    "planeado": "Mecanizado de la superficie de culata o bloque para lograr planitud y sellado adecuado.",
    "holgura": "Juego o separación controlada entre dos piezas móviles acopladas.",
    "plastigage": "Filamento calibrado deformable para medir holgura radial en cojinetes al aplicar torque.",
    "camisa": "Cilindro postizo (seca o húmeda) instalado en el bloque para recuperar medida o reparar daños.",
    "asiento de valvula": "Superficie cónica en la culata donde sella la válvula para retener compresión.",
    "guia de valvula": "Casquillo que guía el vástago de la válvula y controla su alineación y lubricación.",
    "esmerilado": "Asentamiento abrasivo fino entre válvula y asiento para verificar estanqueidad.",
    "reglaje": "Calibración de la holgura de válvulas según especificación del fabricante.",
    "torque": "Par de apriete aplicado a pernos o tuercas según manual técnico.",
    "particulas magneticas": "Ensayo no destructivo para detectar fisuras superficiales o subsuperficiales en piezas ferromagnéticas.",
    "balanceo": "Equilibrado dinámico/estático del cigüeñal y conjuntos rotativos para reducir vibraciones.",
    "rodaje": "Etapa inicial de operación controlada para el asentamiento adecuado de piezas rectificadas.",
    "gnv": "Gas Natural Vehicular, combustible de mayor temperatura de combustión y menor lubricidad en válvulas."
}

# ---------------------------------------------------------------------------
# 2. BASE DE CONOCIMIENTO DE REGLAS DE PRODUCCIÓN (22 REGLAS IF-THEN)
# ---------------------------------------------------------------------------
REGLAS = [
    {
        "id": "R01",
        "prioridad": 90,
        "condiciones": [("sintoma_principal", "==", "humo_azul"), ("prueba_humeda_sube", "==", "si")],
        "hechos_inferidos": {"origen_aceite": "anillos_cilindro", "requiere_rectificar_bloque": True},
        "diagnostico": {
            "pieza": "BLOQUE",
            "titulo": "Desgaste de anillos y/o cilindros (prueba húmeda positiva)",
            "accion": "Medir ovalidad/conicidad con comparador; rectificar cilindros a sobremedida, bruñir y montar pistones y anillos nuevos según manual.",
            "verificacion": "Revisar filtro de aire, ventilación del cárter y tolerancias del fabricante."
        }
    },
    {
        "id": "R02",
        "prioridad": 88,
        "condiciones": [("sintoma_principal", "==", "humo_azul"), ("prueba_humeda_sube", "==", "no")],
        "hechos_inferidos": {"origen_aceite": "culata_valvulas", "requiere_rectificar_culata": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Paso de aceite por guías o retenes de válvula",
            "accion": "Evaluar juego radial de guías de válvula; cambiar retenes y guías desgastadas, rectificar asientos y esmerilar válvulas.",
            "verificacion": "Comprobar holgura de vástago y reglaje de válvulas según manual."
        }
    },
    {
        "id": "R03",
        "prioridad": 85,
        "condiciones": [("sintoma_principal", "==", "humo_azul"), ("combustible", "==", "gnv")],
        "hechos_inferidos": {"riesgo_termico_valvulas": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Consumo de aceite y desgaste térmico asociado a GNV",
            "accion": "Inspeccionar guías, retenes y asientos de válvula (especialmente escape) por alta temperatura en operación con GNV.",
            "verificacion": "Verificar mezcla y avance de encendido del equipo GNV tras la reparación."
        }
    },
    {
        "id": "R04",
        "prioridad": 95,
        "condiciones": [("sintoma_principal", "==", "humo_blanco"), ("aceite_lechoso", "==", "si")],
        "hechos_inferidos": {"contaminacion_refrigerante": True, "requiere_rectificar_culata": True},
        "diagnostico": {
            "pieza": "CULATA / BLOQUE",
            "titulo": "Comunicación de refrigerante hacia aceite (empaquetadura, culata o fisura)",
            "accion": "Realizar prueba hidráulica o tintes en culata, medir planeado con regla y galgas, planear culata y cambiar empaquetadura.",
            "verificacion": "Si persiste fuga, realizar prueba hidráulica al bloque y descartar fisuras."
        }
    },
    {
        "id": "R05",
        "prioridad": 82,
        "condiciones": [("sintoma_principal", "==", "humo_blanco"), ("aceite_lechoso", "==", "no")],
        "hechos_inferidos": {"posible_fuga_camara": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Posible paso leve de refrigerante a cámara o combustión incompleta",
            "accion": "Efectuar prueba de presión de enfriamiento, detección de gases en radiador y medición de planitud de culata.",
            "verificacion": "Confirmar si el humo es vapor de refrigerante o combustible/inyección según el caso."
        }
    },
    {
        "id": "R06",
        "prioridad": 96,
        "condiciones": [("sintoma_principal", "==", "golpeteo"), ("ruido_sube_rpm", "==", "si"), ("presion_aceite_baja", "==", "si")],
        "hechos_inferidos": {"riesgo_cojinetes_ciguenal": True, "requiere_rectificar_ciguenal": True},
        "diagnostico": {
            "pieza": "CIGÜEÑAL",
            "titulo": "Alto riesgo de desgaste o daño en cojinetes de biela/bancada y muñones",
            "accion": "Detener operación para evitar fundición; medir muñones con micrómetro, rectificar a submedida y montar cojinetes nuevos.",
            "verificacion": "Limpiar conductos de lubricación, comprobar bomba de aceite y medir holgura con plastigage."
        }
    },
    {
        "id": "R07",
        "prioridad": 84,
        "condiciones": [("sintoma_principal", "==", "golpeteo"), ("ruido_sube_rpm", "==", "si"), ("presion_aceite_baja", "==", "no")],
        "hechos_inferidos": {"revision_juego_movil": True},
        "diagnostico": {
            "pieza": "CIGÜEÑAL / BLOQUE",
            "titulo": "Golpeteo mecánico vinculado a régimen de giro con presión de aceite normal",
            "accion": "Inspeccionar holgura de pistones/pernos, estado de muñones y balanceo del conjunto cigüeñal-volante-polea.",
            "verificacion": "Verificar tolerancias de holgura radial y axial en manual del fabricante."
        }
    },
    {
        "id": "R08",
        "prioridad": 80,
        "condiciones": [("sintoma_principal", "==", "golpeteo"), ("ruido_sube_rpm", "==", "no")],
        "hechos_inferidos": {"revision_tren_valvulas": True, "requiere_rectificar_culata": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Ruido asociado a tren de válvulas, reglaje o taqués",
            "accion": "Verificar holgura de válvulas con galgas, inspección de levas, balancines y taqués, y rectificar asientos/válvulas si corresponde.",
            "verificacion": "Ajustar reglaje en frío o caliente según especificación del motor."
        }
    },
    {
        "id": "R09",
        "prioridad": 92,
        "condiciones": [("presion_aceite_baja", "==", "si"), ("requiere_rectificar_ciguenal", "==", True)],
        "hechos_inferidos": {"mecanizado_munones_obligatorio": True},
        "diagnostico": {
            "pieza": "CIGÜEÑAL",
            "titulo": "Baja presión de aceite con rectificación de cigüeñal requerida",
            "accion": "Rectificar muñones de bancada y biela a submedida, sustituir cojinetes y verificar bomba, colador y válvulas de alivio.",
            "verificacion": "Comprobar presión de aceite con manómetro tras el armado inicial."
        }
    },
    {
        "id": "R10",
        "prioridad": 78,
        "condiciones": [("presion_aceite_baja", "==", "si"), ("requiere_rectificar_ciguenal", "==", False)],
        "hechos_inferidos": {"revision_circuito_lubricacion": True},
        "diagnostico": {
            "pieza": "CIGÜEÑAL / LUBRICACIÓN",
            "titulo": "Baja presión de aceite sin indicio inicial de daño grave en muñones",
            "accion": "Revisar nivel/viscosidad del aceite, colador del cárter, bomba de aceite y medir holgura de cojinetes con plastigage.",
            "verificacion": "Medir presión en frío y en caliente con manómetro calibrado."
        }
    },
    {
        "id": "R11",
        "prioridad": 91,
        "condiciones": [("sintoma_principal", "==", "sin_compresion"), ("prueba_humeda_sube", "==", "si")],
        "hechos_inferidos": {"perdida_compresion_anillos": True, "requiere_rectificar_bloque": True},
        "diagnostico": {
            "pieza": "BLOQUE",
            "titulo": "Pérdida de compresión por desgaste de anillos o cilindros",
            "accion": "Realizar prueba de fugas hacia cárter, medir cilindros y rectificar a sobremedida con pistones y anillos nuevos.",
            "verificacion": "Controlar conicidad, ovalidad y luz entre puntas de anillos según manual."
        }
    },
    {
        "id": "R12",
        "prioridad": 90,
        "condiciones": [("sintoma_principal", "==", "sin_compresion"), ("prueba_humeda_sube", "==", "no")],
        "hechos_inferidos": {"perdida_compresion_culata": True, "requiere_rectificar_culata": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Pérdida de compresión por válvulas, asientos o empaquetadura",
            "accion": "Ejecutar prueba de fuga de aire (admisión/escape/radiador), rectificar válvulas y asientos, y verificar planitud de culata.",
            "verificacion": "Comprobar sincronización de distribución y reglaje de válvulas."
        }
    },
    {
        "id": "R13",
        "prioridad": 89,
        "condiciones": [("sintoma_principal", "==", "sobrecalentamiento"), ("aceite_lechoso", "==", "si")],
        "hechos_inferidos": {"recalentamiento_con_fuga_interna": True, "requiere_rectificar_culata": True},
        "diagnostico": {
            "pieza": "CULATA / BLOQUE",
            "titulo": "Sobrecalentamiento con posible deformación/fisura y mezcla de fluidos",
            "accion": "Medir alabeo de culata, realizar prueba hidráulica/tintes, planear superficie y sustituir empaquetadura.",
            "verificacion": "Revisar radiador, termostato, bomba de agua y ventilador antes de poner en marcha."
        }
    },
    {
        "id": "R14",
        "prioridad": 76,
        "condiciones": [("sintoma_principal", "==", "sobrecalentamiento"), ("aceite_lechoso", "==", "no")],
        "hechos_inferidos": {"recalentamiento_sin_mezcla_evidente": True},
        "diagnostico": {
            "pieza": "CULATA / REFRIGERACIÓN",
            "titulo": "Sobrecalentamiento sin evidencia visible de aceite emulsionado",
            "accion": "Inspeccionar termostato, bomba de agua, radiador y ventilación; verificar planitud de culata si hubo temperatura excesiva.",
            "verificacion": "Realizar prueba de presión y gases en sistema de refrigeración."
        }
    },
    {
        "id": "R15",
        "prioridad": 87,
        "condiciones": [("requiere_rectificar_bloque", "==", True), ("combustible", "==", "diesel")],
        "hechos_inferidos": {"enfasis_torque_y_camisas_diesel": True},
        "diagnostico": {
            "pieza": "BLOQUE (DIÉSEL)",
            "titulo": "Rectificación de bloque diésel: atención a camisas, alturas y esfuerzos",
            "accion": "Medir desgaste de cilindros, altura/saliente de camisas (si aplica) y mecanizar a sobremedida o encamisar según manual.",
            "verificacion": "Respetar estrictamente pares de apriete, ángulos y tolerancias de motores diésel."
        }
    },
    {
        "id": "R16",
        "prioridad": 86,
        "condiciones": [("requiere_rectificar_culata", "==", True), ("combustible", "==", "gnv")],
        "hechos_inferidos": {"enfasis_asientos_gnv": True},
        "diagnostico": {
            "pieza": "CULATA (GNV)",
            "titulo": "Rectificación de culata en motor a GNV: refuerzo en asientos y válvulas",
            "accion": "Rectificar o sustituir asientos y válvulas con especificaciones térmicas adecuadas y verificar planitud y guías.",
            "verificacion": "Ajustar holgura de válvulas y solicitar revisión de mezcla/avance en taller GNV."
        }
    },
    {
        "id": "R17",
        "prioridad": 83,
        "condiciones": [("requiere_rectificar_ciguenal", "==", True), ("ruido_sube_rpm", "==", "si")],
        "hechos_inferidos": {"verificar_fisuras_ciguenal": True},
        "diagnostico": {
            "pieza": "CIGÜEÑAL",
            "titulo": "Inspección de rectitud y fisuras previa a rectificar cigüeñal",
            "accion": "Comprobar deflexión/alabeo entre puntos o bloques en V e inspección por partículas magnéticas antes de rectificar muñones.",
            "verificacion": "Evaluar balanceo del cigüeñal con volante y polea tras el mecanizado."
        }
    },
    {
        "id": "R18",
        "prioridad": 79,
        "condiciones": [("requiere_rectificar_bloque", "==", True), ("prueba_humeda_sube", "==", "si")],
        "hechos_inferidos": {"planificar_bruñido_y_pistones": True},
        "diagnostico": {
            "pieza": "BLOQUE",
            "titulo": "Acabado de cilindro y ajuste de pistón/anillos",
            "accion": "Rectificar cilindro a sobremedida, realizar bruñido con rayado cruzado y verificar holgura pistón-cilindro según manual.",
            "verificacion": "Limpiar minuciosamente residuos abrasivos antes del montaje."
        }
    },
    {
        "id": "R19",
        "prioridad": 77,
        "condiciones": [("requiere_rectificar_culata", "==", True), ("perdida_compresion_culata", "==", True)],
        "hechos_inferidos": {"pruebas_estanqueidad_culata": True},
        "diagnostico": {
            "pieza": "CULATA",
            "titulo": "Recuperación de sellado en cámara de combustión y válvulas",
            "accion": "Rectificar asientos y caras de válvula, cambiar guías/retenes con juego y efectuar prueba de estanqueidad.",
            "verificacion": "Planear culata si excede alabeo máximo y usar empaquetadura nueva con torque indicado."
        }
    },
    {
        "id": "R20",
        "prioridad": 75,
        "condiciones": [("sintoma_principal", "==", "falla_potencia"), ("prueba_humeda_sube", "==", "no")],
        "hechos_inferidos": {"descartar_encendido_y_revisar_compresion": True},
        "diagnostico": {
            "pieza": "GENERAL / CULATA",
            "titulo": "Falla de potencia o marcha irregular: descartar encendido/combustible y medir compresión",
            "accion": "Revisar bujías/bobinas, presión de combustible, códigos de falla y realizar prueba de compresión por cilindro.",
            "verificacion": "Si hay compresión baja o desigual, derivar evaluación de válvulas, culata o cilindros."
        }
    },
    {
        "id": "R21",
        "prioridad": 74,
        "condiciones": [("sintoma_principal", "==", "falla_potencia"), ("prueba_humeda_sube", "==", "si")],
        "hechos_inferidos": {"perdida_compresion_por_desgaste_cilindro": True},
        "diagnostico": {
            "pieza": "BLOQUE",
            "titulo": "Pérdida de potencia asociada a baja compresión corregida con aceite",
            "accion": "Medir compresión y desgaste de cilindros; planificar rectificación a sobremedida, pistones y anillos nuevos según manual.",
            "verificacion": "Confirmar compresión pareja en todos los cilindros."
        }
    },
    {
        "id": "R22",
        "prioridad": 70,
        "condiciones": [("sintoma_principal", "==", "otro")],
        "hechos_inferidos": {"requiere_diagnostico_presencial": True},
        "diagnostico": {
            "pieza": "GENERAL",
            "titulo": "Diagnóstico preliminar incompleto: requiere inspección y mediciones en taller",
            "accion": "Realizar inspección visual, prueba de compresión, medición de presión de aceite y revisión de fugas/ruidos.",
            "verificacion": "Consultar manual del fabricante para tolerancias y torques específicos."
        }
    }
]


# ---------------------------------------------------------------------------
# 3. MOTOR DE INFERENCIA (ENCADENAMIENTO HACIA ADELANTE + RESOLUCIÓN CONFLICTOS)
# ---------------------------------------------------------------------------
def _evaluar_condicion(hechos, cond):
    var, op, esperado = cond
    if var not in hechos:
        return False
    actual = hechos[var]
    if op == "==":
        return actual == esperado
    if op == "!=":
        return actual != esperado
    return False


def inferir(hechos_iniciales):
    """
    Encadenamiento hacia adelante con resolución de conflictos por:
    1) Prioridad de la regla (descendente)
    2) Cantidad de condiciones cumplidas (especificidad, descendente)
    3) Orden de definición (id de regla)
    """
    memoria = dict(hechos_iniciales)
    reglas_disparadas = set()
    conclusiones = []
    trace = []
    ciclo = 0

    while True:
        ciclo += 1
        candidatas = []
        for r in REGLAS:
            if r["id"] in reglas_disparadas:
                continue
            if all(_evaluar_condicion(memoria, c) for c in r["condiciones"]):
                candidatas.append(r)

        if not candidatas:
            trace.append(f"Ciclo {ciclo}: no hay más reglas activables. Fin de inferencia.")
            break

        candidatas.sort(key=lambda r: (-r["prioridad"], -len(r["condiciones"]), r["id"]))
        elegida = candidatas[0]
        reglas_disparadas.add(elegida["id"])

        nuevos_hechos = []
        for k, v in elegida.get("hechos_inferidos", {}).items():
            if memoria.get(k) != v:
                memoria[k] = v
                nuevos_hechos.append(f"{k}={v}")

        diag = elegida["diagnostico"]
        conclusiones.append({
            "regla": elegida["id"],
            "prioridad": elegida["prioridad"],
            "pieza": diag["pieza"],
            "titulo": diag["titulo"],
            "accion": diag["accion"],
            "verificacion": diag["verificacion"]
        })

        trace.append(
            f"Ciclo {ciclo} -> Dispara {elegida['id']} (prio={elegida['prioridad']}, "
            f"cond={len(elegida['condiciones'])}, candidatas={len(candidatas)}): "
            f"diagnostico='{diag['titulo']}'"
            + (f" | nuevos hechos: {', '.join(nuevos_hechos)}" if nuevos_hechos else "")
        )

    return {
        "hechos_finales": memoria,
        "conclusiones": conclusiones,
        "trace": trace
    }


def formatear_resultado_inferencia(resultado):
    lineas = []
    lineas.append("=== RESULTADO DEL MOTOR DE INFERENCIA (FORWARD CHAINING) ===")
    if not resultado["conclusiones"]:
        lineas.append("No se dispararon reglas específicas con los datos ingresados.")
    else:
        for idx, c in enumerate(resultado["conclusiones"], 1):
            lineas.append(f"\n[{idx}] Regla {c['regla']} (Prioridad {c['prioridad']}) | Pieza: {c['pieza']}")
            lineas.append(f"    Diagnóstico : {c['titulo']}")
            lineas.append(f"    Acción      : {c['accion']}")
            lineas.append(f"    Verificación: {c['verificacion']}")

    lineas.append("\n--- RASTRO DE EJECUCIÓN (TRACE) ---")
    for paso in resultado["trace"]:
        lineas.append("  * " + paso)

    lineas.append("\nNota: Las tolerancias dimensionales, holguras y torques deben verificarse en el manual del fabricante.")
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# 4. FUNCIONES DE CONSULTA RÁPIDA, GLOSARIO Y CLI GUIADA
# ---------------------------------------------------------------------------
def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return "".join(c if c.isalnum() else " " for c in texto)


def buscar_kb(pregunta):
    n = " " + normalizar(pregunta) + " "
    puntos = []
    for e in KB:
        p = sum(len(k.split()) + 1 for k in e["k"] if normalizar(k).strip() in n)
        if p:
            puntos.append((p, e))
    puntos.sort(key=lambda x: -x[0])
    return [e for _, e in puntos[:2]]


def a_texto(md):
    salida = []
    for linea in md.split("\n"):
        if linea.startswith("## "):
            salida.append("")
            salida.append(linea[3:].upper())
            salida.append("-" * len(linea[3:]))
        else:
            salida.append(linea.replace("**", "").replace("`", ""))
    return "\n".join(salida).strip()


NOMBRE_CAT = {c: n.split("  ")[0] for c, n in CATEGORIAS}


def titulo_caso(e):
    return "=== CASO %d: %s  [%s] ===" % (e["n"], e["t"].upper(), NOMBRE_CAT[e["c"]])


def listar_casos(cat=None):
    lineas = []
    for c, nombre in CATEGORIAS:
        if cat and c != cat:
            continue
        lineas.append("")
        lineas.append(nombre)
        lineas.append("-" * len(nombre))
        for e in KB:
            if e["c"] == c:
                lineas.append("  %2d. %s" % (e["n"], e["t"]))
    lineas.append("")
    lineas.append('Escribe "caso N" para ver uno completo (ej: caso 5) o "diagnosticar" para entrevista guiada.')
    return "\n".join(lineas).strip()


def mostrar_caso(num):
    for e in KB:
        if e["n"] == num:
            return titulo_caso(e) + "\n" + a_texto(e["a"])
    return 'No existe el caso %d. Hay casos del 1 al %d. Escribe "casos" para verlos.' % (num, len(KB))


def glosario(termino=""):
    t = normalizar(termino).strip()
    if not t:
        filas = ["GLOSARIO TÉCNICO (escribe: glosario <termino>)", ""]
        for k in sorted(GLOSARIO):
            filas.append("  - " + k)
        return "\n".join(filas)
    for k, v in GLOSARIO.items():
        if t == k or t in k or k in t:
            return k.upper() + ": " + v
    return 'No tengo "%s" en el glosario. Escribe "glosario" para ver los términos.' % termino.strip()


def _preguntar_opcion(prompt, opciones_dict):
    while True:
        print(prompt)
        for clave, desc in opciones_dict.items():
            print(f"  {clave}) {desc}")
        try:
            resp = input("Selecciona una opción > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None
        if resp in opciones_dict:
            return resp
        print("Entrada no válida. Por favor elige una de las opciones listadas.")


def entrevista_guiada():
    print("\n--- DIAGNÓSTICO GUIADO DE RECTIFICADORA ---")
    sintoma_sel = _preguntar_opcion(
        "1. ¿Cuál es el síntoma principal observado en el motor?",
        {
            "1": "Humo azul o consumo elevado de aceite",
            "2": "Humo blanco o pérdida/presencia de refrigerante",
            "3": "Golpeteo o ruido metálico",
            "4": "Sin compresión o compresión muy baja",
            "5": "Sobrecalentamiento del motor",
            "6": "Falla, temblor o pérdida de potencia",
            "7": "Otro síntoma"
        }
    )
    if sintoma_sel is None:
        return None

    mapa_sintoma = {
        "1": "humo_azul",
        "2": "humo_blanco",
        "3": "golpeteo",
        "4": "sin_compresion",
        "5": "sobrecalentamiento",
        "6": "falla_potencia",
        "7": "otro"
    }
    hechos = {"sintoma_principal": mapa_sintoma[sintoma_sel]}

    comb_sel = _preguntar_opcion(
        "2. ¿Qué combustible utiliza el motor?",
        {
            "1": "Gasolina",
            "2": "Diésel",
            "3": "GNV (Gas Natural Vehicular)"
        }
    )
    if comb_sel is None:
        return None
    hechos["combustible"] = {"1": "gasolina", "2": "diesel", "3": "gnv"}[comb_sel]

    if hechos["sintoma_principal"] in ("humo_azul", "sin_compresion", "falla_potencia"):
        hum_sel = _preguntar_opcion(
            "3. En prueba húmeda (con unas gotas de aceite en el cilindro), ¿sube la compresión/mejora?",
            {"1": "Sí (si)", "2": "No (no)", "3": "No realizada"}
        )
        if hum_sel is None:
            return None
        hechos["prueba_humeda_sube"] = {"1": "si", "2": "no", "3": "no_aplica"}[hum_sel]

    if hechos["sintoma_principal"] in ("humo_blanco", "sobrecalentamiento"):
        ace_sel = _preguntar_opcion(
            "3. ¿Se observa aceite emulsionado (color lechoso) o refrigerante mezclado?",
            {"1": "Sí (si)", "2": "No (no)"}
        )
        if ace_sel is None:
            return None
        hechos["aceite_lechoso"] = {"1": "si", "2": "no"}[ace_sel]

    if hechos["sintoma_principal"] == "golpeteo":
        rpm_sel = _preguntar_opcion(
            "3. ¿El ruido aumenta o cambia claramente al acelerar (subir RPM)?",
            {"1": "Sí (si)", "2": "No (no)"}
        )
        if rpm_sel is None:
            return None
        hechos["ruido_sube_rpm"] = {"1": "si", "2": "no"}[rpm_sel]

    pres_sel = _preguntar_opcion(
        "4. ¿Existe baja presión de aceite o testigo/alerta de presión de aceite?",
        {"1": "Sí (si)", "2": "No (no)"}
    )
    if pres_sel is None:
        return None
    hechos["presion_aceite_baja"] = {"1": "si", "2": "no"}[pres_sel]

    return inferir(hechos)


def responder_base(pregunta):
    entradas = buscar_kb(pregunta)
    if not entradas:
        return (
            "No encontré coincidencia directa en la base de casos.\n"
            'Escribe "diagnosticar" para responder preguntas guiadas paso a paso, '
            'o "casos" para ver los %d casos disponibles.' % len(KB)
        )
    partes = [titulo_caso(e) + "\n" + a_texto(e["a"]) for e in entradas]
    return "\n\n".join(partes)


AYUDA = (
    "COMANDOS DISPONIBLES\n"
    "  diagnosticar                           -> entrevista guiada con motor de inferencia (%d reglas IF-THEN)\n" % len(REGLAS)
    + "  casos                                  -> lista los %d casos por pieza\n" % len(KB)
    + "  bloque / culata / ciguenal / general   -> filtra casos por pieza\n"
    + "  caso N                                 -> muestra el caso número N completo\n"
    + "  glosario [termino]                     -> consulta términos de rectificadora\n"
    + "  ayuda                                  -> muestra esta ayuda\n"
    + "  salir                                  -> termina el programa\n"
    "También puedes escribir un síntoma (ej: \"humo azul\", \"golpeteo\", \"sin compresion\")."
)


def comando(pregunta):
    p = normalizar(pregunta).split()
    if not p:
        return None
    if p[0] in ("ayuda", "menu", "help"):
        return AYUDA
    if p == ["casos"] or p == ["lista"]:
        return listar_casos()
    cats = {
        "bloque": "bloque", "bloques": "bloque",
        "culata": "culata", "culatas": "culata",
        "ciguenal": "ciguenal", "ciguenales": "ciguenal",
        "general": "general"
    }
    if len(p) == 1 and p[0] in cats:
        return listar_casos(cats[p[0]])
    if len(p) == 2 and p[0] == "caso" and p[1].isdigit():
        return mostrar_caso(int(p[1]))
    if len(p) == 1 and p[0].isdigit():
        return mostrar_caso(int(p[0]))
    if p[0] == "glosario":
        return glosario(" ".join(p[1:]))
    return None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    print("=" * 64)
    print(" SISTEMA EXPERTO DE DIAGNÓSTICO — RECTIFICADORA DE MOTORES")
    print(f" Base de reglas: {len(REGLAS)} reglas IF-THEN | Casos: {len(KB)} | Glosario: {len(GLOSARIO)} términos")
    print(' Escribe "diagnosticar" para diagnóstico guiado o "ayuda" para ver comandos.')
    print("=" * 64)

    while True:
        try:
            pregunta = input("\nTu consulta > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if not pregunta:
            print("Por favor ingresa una consulta o comando (escribe 'ayuda' para ver opciones).")
            continue

        norm = normalizar(pregunta).strip()
        if norm in ("salir", "exit", "chau", "adios"):
            print("Hasta luego.")
            break

        if norm in ("diagnosticar", "diagnostico", "guiado", "entrevista"):
            res = entrevista_guiada()
            if res is not None:
                print("\n" + formatear_resultado_inferencia(res))
            continue

        extra = comando(pregunta)
        if extra:
            print("\n" + extra)
            continue

        print("\n" + responder_base(pregunta))


if __name__ == "__main__":
    main()
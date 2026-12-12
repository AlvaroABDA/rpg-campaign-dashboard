"""
ALIEN RPG (Year Zero Engine / Free League) - Campaign Rules Engine
Contiene especificaciones oficiales de Carreras, Atributos, Habilidades,
Talentos de Carrera, Talentos Generales y Preguntas de Debriefing de Experiencia.
"""

CAREERS = {
    "marine": {
        "id": "marine",
        "name": "Marine Colonial",
        "name_en": "Colonial Marine",
        "key_attribute": "strength",
        "career_skills": ["close_combat", "stamina", "ranged_combat"],
        "description": "Fuerza militar de choque en la frontera. Entrenado para combate táctico, operaciones de asalto y supervivencia bajo fuego enemigo.",
        "typical_gear": [
            "Fusil de pulsos M41A o Escopeta táctica",
            "Armadura de combate M3 (Armadura 6)",
            "Localizador de movimiento personal",
            "2x Cargas de munición recargadas",
            "Raciones de campaña MRE"
        ],
        "talents": [
            {
                "id": "overkill",
                "name": "Furia ciega (Overkill)",
                "description": "Al disparar o combatir cuerpo a cuerpo, si sufres Pánico o fallas, puedes gastar 1 punto de Estrés adicional para volver a tirar todos los dados fallidos."
            },
            {
                "id": "past_love",
                "name": "Amor del pasado (Past Love)",
                "description": "Tienes un recuerdo o vínculo imborrable. Una vez por sesión, contemplar una foto o recuerdo de ese ser querido te reduce a 0 el nivel de Estrés de inmediato."
            },
            {
                "id": "weapon_specialist",
                "name": "Especialista en armas (Weapon Specialist)",
                "description": "Elige un arma específica (ej. Fusil de pulsos M41A). Obtienes un bonificador de +2 dados en todas las tiradas de ataque con esa arma elegida."
            }
        ]
    },
    "marshal": {
        "id": "marshal",
        "name": "Marshal Colonial",
        "name_en": "Colonial Marshal",
        "key_attribute": "knowledge",
        "career_skills": ["ranged_combat", "observation", "command"],
        "description": "La ley y el orden en los puestos más remotos de la galaxia. Investiga delitos, controla disturbios y mantiene la disciplina civil.",
        "typical_gear": [
            "Revólver de servicio pesado .357 Magnum o Escopeta",
            "Chaleco blindado ligero (Armadura 3)",
            "Esposas de polímero reforzado",
            "Placa y terminal de credenciales coloniales",
            "Linterna táctica halógena"
        ],
        "talents": [
            {
                "id": "authority",
                "name": "Autoridad colonial (Authority)",
                "description": "Tu presencia impone respeto oficial. Obtienes +2 dados en tiradas de Mando (Command) frente a colonos o civiles bajo jurisdicción colonial."
            },
            {
                "id": "investigator",
                "name": "Investigador nato (Investigator)",
                "description": "Al inspeccionar escenas del crimen o áreas sospechosas con Observación, con un solo éxito obtienes 2 pistas o respuestas adicionales del Director."
            },
            {
                "id": "subdual",
                "name": "Reducción incruenta (Subdual)",
                "description": "En combate cuerpo a cuerpo puedes elegir noquear y someter al objetivo sin causarle daño letal ni heridas críticas permanentes."
            }
        ]
    },
    "company_agent": {
        "id": "company_agent",
        "name": "Representante de la Compañía",
        "name_en": "Company Agent",
        "key_attribute": "empathy",
        "career_skills": ["comtech", "command", "manipulation"],
        "description": "Ojos, oídos y chequera de Weyland-Yutani. Protege los intereses corporativos, las muestras biológicas y la rentabilidad de la misión a cualquier precio.",
        "typical_gear": [
            "Pistola de bolsillo de polímero encubierta",
            "Traje formal presurizado corporativo",
            "Terminal Datapad de acceso ejecutivo Nivel 3",
            "Tarjeta de crédito corporativa ilimitada",
            "Maletín de contención de muestras presurizado"
        ],
        "talents": [
            {
                "id": "company_special_order",
                "name": "Orden Especial 937 (Special Order)",
                "description": "Una vez por sesión, puedes declarar que un objetivo o recurso es Prioridad Corporativa 1, ganando +2 dados a todas las acciones para asegurarlo."
            },
            {
                "id": "cunning",
                "name": "Astucia corporativa (Cunning)",
                "description": "Tus palabras manipulan las debilidades ajenas. Obtienes +2 dados en tiradas de Manipulación al negociar contratos, sobornos o coacciones."
            },
            {
                "id": "take_the_fall",
                "name": "Que cargue otro (Take the Fall)",
                "description": "Cuando alguien vaya a sufrir una consecuencia negativa por un fallo grupal o crisis, puedes desviar la culpa hacia un NPC o rival cercano."
            }
        ]
    },
    "roughneck": {
        "id": "roughneck",
        "name": "Mozo de Carga / Minero",
        "name_en": "Roughneck",
        "key_attribute": "strength",
        "career_skills": ["heavy_machinery", "close_combat", "stamina"],
        "description": "Trabajador rudo del espacio profundo. Maneja maquinaria pesada, perforadoras, cargadores mecánicos y repara fallos estructurales a golpes.",
        "typical_gear": [
            "Soplete de corte industrial o Llave pesada",
            "Mono de trabajo de alta resistencia (Armadura 2)",
            "Arnés de herramientas y cortador térmico",
            "Linterna frontal estanca",
            "Petaca metálica con licor sintético"
        ],
        "talents": [
            {
                "id": "true_grit",
                "name": "Coraje a toda prueba (True Grit)",
                "description": "Tu resistencia al dolor es legendaria. Cuando recibas una herida crítica, puedes gastar 1 punto de Estrés para volver a tirar el resultado en la tabla crítica."
            },
            {
                "id": "resilient",
                "name": "Duro de pelar (Resilient)",
                "description": "Tu cuerpo absorbe castigo continuo. Tu salud máxima aumenta de forma permanente en +2 puntos por encima de tu Fuerza."
            },
            {
                "id": "pack_mule",
                "name": "Mula de carga (Pack Mule)",
                "description": "Puedes transportar el doble de objetos y equipo de lo habitual antes de sufrir sobrecarga o penalizaciones al movimiento."
            }
        ]
    },
    "medic": {
        "id": "medic",
        "name": "Médico",
        "name_en": "Medic",
        "key_attribute": "empathy",
        "career_skills": ["observation", "survival", "medical_aid"],
        "description": "Facultativo sanitario de la estación. Cura heridas de bala, trata infecciones desconocidas, realiza cirugías de urgencia y mantiene viva a la tripulación.",
        "typical_gear": [
            "Botiquín de primeros auxilios médico de campaña",
            "Inyector de neuroestimulantes e hipodérmicas",
            "Bisturí quirúrgico ultrasónico",
            "Escáner biomédico personal",
            "Mono sanitario estéril presurizado"
        ],
        "talents": [
            {
                "id": "field_medic",
                "name": "Médico de campaña (Field Medic)",
                "description": "Tus curaciones son rápidas y vitales. Una tirada con éxito de Primeros Auxilios cura +1 punto de Salud adicional a cualquier paciente."
            },
            {
                "id": "calm_counsel",
                "name": "Consejo calmante (Calm Counsel)",
                "description": "Puedes hablar con calma a un compañero en pánico. Una tirada con éxito de Primeros Auxilios o Mando reduce el Estrés del paciente en 2 puntos."
            },
            {
                "id": "compassion",
                "name": "Compasión hipocrática (Compassion)",
                "description": "Cuando sufres daño o arriesgas tu vida para asistir a un compañero herido en el mismo asalto, ignoras los efectos del pánico durante ese turno."
            }
        ]
    },
    "officer": {
        "id": "officer",
        "name": "Oficial de Nave / Estación",
        "name_en": "Officer",
        "key_attribute": "empathy",
        "career_skills": ["piloting", "ranged_combat", "command"],
        "description": "Líder de dotación o capitán. Toma decisiones tácticas difíciles bajo máxima presión, coordina evacuaciones y mantiene la moral del equipo.",
        "typical_gear": [
            "Pistola de servicio M4A3 con linterna",
            "Uniforme oficial con insignias y gorra",
            "Radio comunicador de largo alcance militar",
            "Binoculares electrónicos de visión nocturna",
            "Reloj cronógrafo analógico de alta precisión"
        ],
        "talents": [
            {
                "id": "field_commander",
                "name": "Comandante de campo (Field Commander)",
                "description": "Puedes dar órdenes claras en combate. Con una tirada de Mando con éxito, otorgas un +1 dado a la siguiente tirada de acción de todos tus aliados."
            },
            {
                "id": "pull_rank",
                "name": "Hacer valer el rango (Pull Rank)",
                "description": "Nadie cuestiona la jerarquía en una emergencia. Puedes forzar a civiles y subordinados a obedecer una orden arriesgada sin sufrir estrés."
            },
            {
                "id": "tactician",
                "name": "Estratega militar (Tactician)",
                "description": "Al inicio de un combate, puedes intercambiar tu carta de iniciativa con la de cualquier compañero voluntario de la tripulación."
            }
        ]
    },
    "pilot": {
        "id": "pilot",
        "name": "Piloto",
        "name_en": "Pilot",
        "key_attribute": "agility",
        "career_skills": ["ranged_combat", "mobility", "piloting"],
        "description": "As de los mandos en naves de descenso, transportes orbitales y vehículos de superficie. Capaz de maniobrar entre tormentas o huir de amenazas a toda velocidad.",
        "typical_gear": [
            "Pistola automática compacta",
            "Traje de vuelo presurizado con casco",
            "Casco con pantalla HUD de telemetría",
            "Kit de navegación orbital de emergencia",
            "Gafas de sol polarizadas anti-radiación"
        ],
        "talents": [
            {
                "id": "flyboy",
                "name": "As de los mandos (Flyboy / Flygirl)",
                "description": "Estás compenetrado con tu nave o vehículo. Tienes +2 dados en cualquier tirada de Pilotaje para maniobras evasivas o aterrizajes límite."
            },
            {
                "id": "full_throttle",
                "name": "A toda máquina (Full Throttle)",
                "description": "Exiges el máximo al motor. Puedes doblar la velocidad de un vehículo en un asalto sin causar daño automático al motor."
            },
            {
                "id": "reckless",
                "name": "Temerario (Reckless)",
                "description": "Tu valentía roza la locura. Cuando una maniobra parece suicida, puedes gastar 1 punto de Estrés para repetir toda la tirada de Pilotaje."
            }
        ]
    },
    "scientist": {
        "id": "scientist",
        "name": "Científico",
        "name_en": "Scientist",
        "key_attribute": "knowledge",
        "career_skills": ["observation", "survival", "comtech"],
        "description": "Investigador de biotecnología, astrofísica o xenobiología. Analiza compuestos químicos, descubre debilidades de fauna alienígena e interactúa con IAs.",
        "typical_gear": [
            "Escáner portátil multiespectral",
            "Terminal Datapad con bases de datos científicas",
            "Muestreador criogénico de tejido estéril",
            "Mono de protección NBQ / Biohazard (Armadura 2)",
            "Linterna UV para detección de fluidos"
        ],
        "talents": [
            {
                "id": "analysis",
                "name": "Análisis rápido (Analysis)",
                "description": "Con una tirada con éxito de Observación, el Director debe revelarte la mayor debilidad táctica o biológica de una criatura o mecanismo."
            },
            {
                "id": "field_experiment",
                "name": "Experimento de campo (Field Experiment)",
                "description": "Puedes sintetizar reactivos químicos, antídotos o ácidos en 1 turno usando materiales disponibles en el laboratorio o entorno."
            },
            {
                "id": "breakthrough",
                "name": "Descubrimiento decisivo (Breakthrough)",
                "description": "Una vez por sesión, puedes gastar 1 punto de Historia para resolver instantáneamente un enigma científico, descifrar un código o reactivar un sistema."
            }
        ]
    },
    "kid": {
        "id": "kid",
        "name": "Niño / Polizón",
        "name_en": "Kid",
        "key_attribute": "agility",
        "career_skills": ["mobility", "observation", "survival"],
        "description": "Joven colono o superviviente menudo. Se esconde en conductos de ventilación, pasa desapercibido entre sombras y posee un instinto de supervivencia inquebrantable.",
        "typical_gear": [
            "Tirachinas o herramienta pequeña de defensa",
            "Muñeco de peluche o juguete personal gastado",
            "Linterna pequeña de llavero",
            "Zapatillas silenciosas de deporte",
            "Chapa de identificación familiar"
        ],
        "talents": [
            {
                "id": "beneath_notice",
                "name": "Pasa desapercibido (Beneath Notice)",
                "description": "Las criaturas hostiles y guardias ignoran tu presencia en el primer asalto de combate si hay un adulto visible cerca."
            },
            {
                "id": "dodge",
                "name": "Evasión ágil (Dodge)",
                "description": "Eres escurridizo como una anguila. Tienes +2 dados en tiradas de Movilidad para esquivar o escapar por conductos estrechos."
            },
            {
                "id": "run_for_your_life",
                "name": "¡Sálvese quien pueda! (Run for Your Life)",
                "description": "Cuando el pánico estalla en el grupo, puedes correr dos zonas de distancia completas en lugar de una sin sufrir chequeo adicional."
            }
        ]
    }
}

GENERAL_TALENTS = [
    {
        "id": "bodyguard",
        "name": "Guardaespaldas (Bodyguard)",
        "description": "Si un enemigo ataca a tu Colega (Buddy) y estás en la misma zona, puedes interponerte y recibir el daño en su lugar."
    },
    {
        "id": "fast_reflexes",
        "name": "Reflejos rápidos (Fast Reflexes)",
        "description": "Al inicio del combate puedes robar 2 cartas de iniciativa y elegir la que prefieras conservar."
    },
    {
        "id": "hard_hitter",
        "name": "Pegador contundente (Hard Hitter)",
        "description": "En combate cuerpo a cuerpo, infliges +1 punto de daño adicional en ataques que impacten con éxito."
    },
    {
        "id": "nerves_of_steel",
        "name": "Nervios de acero (Nerves of Steel)",
        "description": "Tu mente está curtida frente al horror. Tienes +2 dados en tiradas de Pánico causadas por xenomorfos o situaciones aterradoras."
    },
    {
        "id": "second_wind",
        "name": "Segundo aliento (Second Wind)",
        "description": "Una vez por turno de descanso, puedes recuperar 1 punto de Salud sin necesidad de atención médica externa."
    },
    {
        "id": "infiltration",
        "name": "Infiltración silenciosa (Infiltration)",
        "description": "Moverse entre sombras o conductos no genera ruido de sensores pasivos ni alerta a centinelas."
    }
]

SKILLS_INFO = {
    "close_combat": {
        "name": "Combate Cuerpo a Cuerpo",
        "name_en": "Close Combat",
        "attribute": "strength",
        "description": "Lucha con puños, cuchillos, herramientas pesadas o armas blancas."
    },
    "heavy_machinery": {
        "name": "Maquinaria Pesada",
        "name_en": "Heavy Machinery",
        "attribute": "strength",
        "description": "Operar cargadores mecánicos, compuertas hidráulicas, grúas y trajes exosensoriales."
    },
    "stamina": {
        "name": "Resistencia",
        "name_en": "Stamina",
        "attribute": "strength",
        "description": "Soportar esfuerzo físico extremo, frío, calor, venenos y radiación."
    },
    "ranged_combat": {
        "name": "Disparo",
        "name_en": "Ranged Combat",
        "attribute": "agility",
        "description": "Disparar fusiles de pulsos, pistolas, escopetas, lanzallamas y armas pesadas."
    },
    "mobility": {
        "name": "Movilidad",
        "name_en": "Mobility",
        "attribute": "agility",
        "description": "Correr, trepar, saltar, esquivar y gatear por conductos presurizados."
    },
    "piloting": {
        "name": "Pilotaje",
        "name_en": "Piloting",
        "attribute": "agility",
        "description": "Pilotar naves de descenso, transportes orbitales, cazas y vehículos de superficie."
    },
    "observation": {
        "name": "Observación",
        "name_en": "Observation",
        "attribute": "knowledge",
        "description": "Detectar amenazas en sensores, encontrar pistas ocultas y leer señales en el entorno."
    },
    "survival": {
        "name": "Supervivencia",
        "name_en": "Survival",
        "attribute": "knowledge",
        "description": "Sobrevivir en entornos planetarios hostiles, encontrar agua/aire y rastrear fauna."
    },
    "comtech": {
        "name": "Tecnología / Comunicaciones",
        "name_en": "Comtech",
        "attribute": "knowledge",
        "description": "Hackear consolas, reparar sistemas de soporte vital, IAs MU/TH/UR y sintetizadores."
    },
    "command": {
        "name": "Mando",
        "name_en": "Command",
        "attribute": "empathy",
        "description": "Liderar a la tripulación, coordinar fuego defensivo y calmar a compañeros en pánico."
    },
    "manipulation": {
        "name": "Manipulación",
        "name_en": "Manipulation",
        "attribute": "empathy",
        "description": "Persuadir, mentir, negociar contratos, interrogar y coaccionar a otros."
    },
    "medical_aid": {
        "name": "Primeros Auxilios",
        "name_en": "Medical Aid",
        "attribute": "empathy",
        "description": "Tratar heridas de bala, detener hemorragias, realizar cirugías y calmar el estrés."
    }
}

ATTRIBUTES_INFO = {
    "strength": {
        "name": "Fuerza",
        "name_en": "Strength",
        "description": "Poder muscular, corpulencia física y resistencia al trauma. Determina la Salud máxima."
    },
    "agility": {
        "name": "Agilidad",
        "name_en": "Agility",
        "description": "Velocidad de reacción, coordinación motora fina y reflejos en combate."
    },
    "knowledge": {
        "name": "Ingenio",
        "name_en": "Wits",
        "description": "Agudeza mental, percepción sensorial, conocimiento científico y templanza táctica."
    },
    "empathy": {
        "name": "Empatía",
        "name_en": "Empathy",
        "description": "Carisma, comprensión de la psicología ajena y fuerza de voluntad emocional."
    }
}

DEBRIEFING_QUESTIONS = [
    {
        "id": "q_participated",
        "text": "¿Participaste activamente en la sesión de juego?",
        "reward": 1,
        "default": True,
        "hint": "Garantizado por asistir y jugar la sesión."
    },
    {
        "id": "q_buddy",
        "text": "¿Arriesgaste tu vida o te sacrificaste por tu Colega (Buddy)?",
        "reward": 1,
        "default": False,
        "hint": "Ponerte en peligro para proteger o salvar a tu vínculo personal."
    },
    {
        "id": "q_rival",
        "text": "¿Desafiaste, saboteaste o te enfrentaste a tu Rival?",
        "reward": 1,
        "default": False,
        "hint": "Generar conflicto o defender tu posición frente a tu adversario en el grupo."
    },
    {
        "id": "q_agenda",
        "text": "¿Avanzaste decisivamente en tu Agenda Personal secreta?",
        "reward": 1,
        "default": False,
        "hint": "Cumplir o progresar en tu objetivo personal del capítulo."
    },
    {
        "id": "q_survived_xeno",
        "text": "¿Sobreviviste a un encuentro letal con un xenomorfo o criatura alienígena?",
        "reward": 1,
        "default": False,
        "hint": "Estar cara a cara con la muerte biológica y salir con vida."
    },
    {
        "id": "q_heroic_act",
        "text": "¿Realizaste una proeza memorable o descubrimiento crítico para la colonia?",
        "reward": 1,
        "default": False,
        "hint": "Acción heroica, hallazgo científico o sacrificio táctico decisivo (a juicio del Director)."
    }
]

XP_COST_SKILL_UPGRADE = 5
XP_COST_NEW_TALENT = 5
MAX_SKILL_LEVEL = 5
MAX_ATTRIBUTE_NORMAL = 4
MAX_ATTRIBUTE_KEY = 5
MIN_ATTRIBUTE = 2
TOTAL_ATTRIBUTE_POINTS = 14
TOTAL_SKILL_POINTS = 10
MAX_STARTING_CAREER_SKILL = 3
MAX_STARTING_OTHER_SKILL = 1


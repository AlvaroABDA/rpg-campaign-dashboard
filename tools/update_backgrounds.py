import json

backgrounds = {
    1: {
        "public": "Lleva años gestionando la colonia de WY. Supervisó la exitosa purificación de la atmósfera, limpiando el amoniaco y permitiendo respirar en las vastas llanuras tipo sabana. Está orgullosa de la infraestructura de primer nivel que han construido.",
        "gm": "Sabe que la terraformación no ha sido tan 'limpia' como los informes de WY afirman. Las criaturas locales se están adaptando demasiado rápido al oxígeno, y las minas de paladio bajo los acantilados de caliza esconden algo más."
    },
    2: {
        "public": "Ex-marine colonial, ahora a cargo de la seguridad. Suele patrullar las inmensas llanuras en los rovers de la colonia y supervisar los perímetros de las granjas de animales terrestres para mantener alejada a la fauna local.",
        "gm": "Ha notado que los ataques de la fauna local a los animales de granja son cada vez más coordinados. Oculta las estadísticas reales de bajas animales para evitar el pánico en la colonia."
    },
    3: {
        "public": "Joven y enérgico, le encanta conducir los rovers a través de las sabanas y los bosques aislados de las islas del continente. Es conocido por su trato amable con los colonos.",
        "gm": "Hace la vista gorda ante el contrabando de pequeñas cantidades de paladio a cambio de favores. Está metido en deudas con gente peligrosa (posiblemente de Erebus)."
    },
    4: {
        "public": "Encargada de monitorizar las gigantescas torres atmosféricas que mantienen el aire libre de bacterias letales y amoniaco. Fascinada por los acantilados blancos y los patrones climáticos.",
        "gm": "Ha detectado anomalías en los filtros: esporas desconocidas están pasando por las torres de purificación. Aún no se lo ha reportado a la Directora Venn."
    },
    5: {
        "public": "Un veterano que asegura que la maquinaria pesada de las minas de paladio y los sistemas de soporte vital de la colonia funcionen 24/7.",
        "gm": "Usa piezas robadas de las instalaciones agrícolas para reparar las minas, ya que WY presiona demasiado con las cuotas de paladio."
    },
    6: {
        "public": "Técnico de campo que pasa semanas tomando muestras geológicas de los inmensos acantilados de caliza y reparando sensores en los bosques aislados.",
        "gm": "Encontró ruinas fósiles extrañas en uno de los acantilados de caliza. Guardó el secreto y planea vender las coordenadas."
    },
    7: {
        "public": "Responsable de coordinar a los androides de trabajo pesados que operan tanto en las llanuras agrícolas como en la extracción minera. Aprecia la infraestructura moderna de la colonia.",
        "gm": "Sabe que varios androides de la serie de trabajo han desarrollado 'tics' extraños tras volver de las minas de paladio, como si estuvieran procesando datos anómalos."
    },
    8: {
        "public": "Modelo sintético diseñado para optimizar el rendimiento agrícola de los animales terrestres traídos a Tau Ceti y asistir en logística.",
        "gm": "Su memoria caché contiene órdenes clasificadas de WY para priorizar la supervivencia de ciertos especímenes locales sobre la vida humana si fuera necesario."
    },
    9: {
        "public": "Médico brillante que estudia los efectos de la aclimatación a largo plazo al nuevo aire purificado de Tau Ceti y trata los accidentes mineros.",
        "gm": "Trata en secreto a colonos con una extraña infección pulmonar no catalogada, encubriéndolo como 'asma alérgica a la sabana'."
    },
    10: {
        "public": "Enfermera dedicada y empática, organiza caminatas de salud mental hacia los márgenes de los bosques para que los colonos disfruten del entorno similar a la Tierra.",
        "gm": "En una de esas caminatas vio algo perturbador en el bosque. Está desarrollando un trastorno de estrés postraumático que oculta a Noren."
    },
    11: {
        "public": "Se encarga del tratamiento de aguas y los filtros secundarios. Se queja constantemente del polvo de caliza blanca que lo atasca todo.",
        "gm": "Ha descubierto que el sistema hídrico subterráneo de la colonia está conectado a cavernas no mapeadas que albergan biomasa desconocida."
    },
    12: {
        "public": "Chef de la colonia. Aprovecha la excelente carne del ganado terrestre criado en las sabanas y algunas plantas locales catalogadas como seguras para dar menús de primer nivel.",
        "gm": "No todas las plantas locales que usa han pasado los estrictos protocolos de bioseguridad. Experimenta buscando el 'sabor perfecto'."
    },
    13: {
        "public": "Conductor de los masivos tractores de minería que cortan los acantilados de caliza para llegar a las vetas de paladio.",
        "gm": "Bebe en horas de servicio debido a la presión. Recientemente atropelló a una gran criatura local y escondió el cadáver por miedo a represalias."
    },
    14: {
        "public": "Profesora de los niños de la colonia. Les enseña sobre el milagro de la terraformación de WY y cómo limpiaron el amoniaco del planeta.",
        "gm": "Sospecha que la historia oficial de WY sobre los primeros colonizadores es falsa, ya que encontró viejos registros de una expedición fallida."
    },
    15: {
        "public": "Botánico encargado de los cultivos de apoyo. Sus invernaderos complementan la dieta de las granjas al aire libre en la sabana.",
        "gm": "Cultiva ilegalmente una cepa de flora local que produce efectos narcóticos muy potentes, vendiéndosela a los mineros estresados."
    },
    16: {
        "public": "Técnico carismático, siempre dispuesto a arreglar comunicadores o sistemas menores. Dice odiar las llanuras abiertas y prefiere el interior.",
        "gm": "Es un agente encubierto de Erebus, buscando sabotear los envíos de paladio de WY y usar el planeta para sus propias rutas."
    },
    17: {
        "public": "Un colono huraño que se dedica a tareas menores en el muelle de carga. Apenas interactúa con los oficiales de WY.",
        "gm": "Sobrevivió a un encuentro con algo en los bosques. Ahora es informante de Erebus, creyendo que WY los usará como conejillos de indias."
    },
    18: {
        "public": "Hábil piloto de lanzaderas de transporte. Conoce la geografía de islas y acantilados blancos mejor que los propios satélites.",
        "gm": "Usa su conocimiento de los vientos y cañones de caliza para ocultar cargamentos de Erebus de los radares de la colonia."
    },
    19: {
        "public": "Un individuo misterioso, rara vez visto. Algunos colonos aseguran haber visto a alguien vagando por los márgenes de los bosques aislados.",
        "gm": "Desertor de una corporación rival o un experimento fallido de WY que escapó a la sabana y ha aprendido a sobrevivir con la fauna."
    },
    20: {
        "public": "Encontrado apenas con vida cerca de las minas de paladio. Se recupera en la enfermería en estado de shock, incapaz de hablar.",
        "gm": "Sabe exactamente qué hay en las profundidades de la mina. Fue atacado por una forma de vida xenomórfica latente."
    },
    21: {
        "public": "Organiza los convoyes de transporte pesados que cruzan las inmensas llanuras entre los distintos sectores de la colonia y las minas.",
        "gm": "Recibe sobornos para 'extraviar' cajas de suministros de alto valor. Está chantajeado por alguien de su pasado."
    },
    22: {
        "public": "Mantiene el enlace de la colonia con el espacio exterior y la red de satélites, lidiando con la estática provocada por los minerales del subsuelo.",
        "gm": "Interceptó transmisiones de WY que ordenaban cuarentena total en caso de 'hallazgos biológicos'. Temiendo lo peor, guarda una copia cifrada."
    },
    23: {
        "public": "Responsable de la red de energía geotérmica que alimenta esta colonia de primer nivel, aprovechando la geología de los acantilados.",
        "gm": "Está robando pequeñas cantidades de energía para alimentar un proyector de señales no autorizado, intentando contactar con su familia fuera del sistema."
    },
    24: {
        "public": "Supervisa los vastos almacenes donde se guarda tanto el paladio refinado como el pienso para el ganado terrestre y alimentos.",
        "gm": "Falsifica los inventarios para ocultar las raciones que faltan, asumiendo que es robo, pero la realidad es que algo grande se está alimentando en el almacén B."
    },
    25: {
        "public": "Minero experimentado que se adentra cada día en las relucientes minas de paladio bajo los acantilados blancos.",
        "gm": "Sufre alucinaciones auditivas en el pozo más profundo. Cree que la montaña 'le habla', síntoma de exposición a esporas alienígenas o locura incipiente."
    },
    26: {
        "public": "Fascinada por cómo la biología local de Tau Ceti coexiste con las especies terrestres introducidas. Pasa sus días en los pastos de la sabana.",
        "gm": "Ha descubierto que las bacterias locales están mutando el ADN del ganado terrestre. Mantiene el silencio para no perder su financiación de WY."
    },
    27: {
        "public": "Trabaja patrullando las barreras perimetrales de la colonia, asegurándose de que los grandes depredadores locales no se acerquen al ganado.",
        "gm": "Es un cobarde. Durante una incursión de la fauna, abandonó a su compañero, quien murió, y mintió en el informe oficial."
    },
    28: {
        "public": "Disfruta de la vida pacífica en la sabana de Tau Ceti, considerándolo el lugar perfecto y seguro para criar a su hijo gracias a la infraestructura de WY.",
        "gm": "Su hijo ha traído a casa una extraña 'mascota' que encontró en el bosque. Leah no le ha dado importancia, pero crece rápido."
    },
    29: {
        "public": "Opera el enjambre de drones que vigila los sistemas de riego, los rebaños y las escarpadas costas de las islas del continente.",
        "gm": "Usa los drones para espiar a otros colonos por puro aburrimiento. Sabe demasiados secretos personales que podrían arruinar vidas."
    },
    30: {
        "public": "Amable y conversador, es el segundo al mando en la cocina. Especialista en adaptar platos de la Tierra con lo poco que da el ecosistema local de forma segura.",
        "gm": "Antiguo convicto que falsificó sus credenciales para escapar a las colonias del Borde. Si seguridad investiga a fondo, será deportado."
    },
    31: {
        "public": "Auditor enviado por WY para asegurar que la alta inversión en infraestructura de la colonia está dando sus frutos en paladio.",
        "gm": "Su verdadera misión es evaluar la viabilidad de usar las llanuras como campo de pruebas biológicas a gran escala. La vida de los colonos es secundaria."
    },
    32: {
        "public": "Una joven enérgica que pasa su tiempo explorando los bordes de la sabana y soñando con ser piloto de las lanzaderas.",
        "gm": "Encontró una instalación subterránea abandonada de la era previa a la terraformación. La usa como escondite secreto, ajena al peligro que alberga."
    }
}

with open(r'c:\Users\Velha\PycharmProjects\rpg-campaign-dashboard\data\characters.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for char in data:
    cid = char.get("id")
    if cid in backgrounds:
        # Update public_info and gm_info
        char["public_info"] = backgrounds[cid]["public"]
        char["gm_info"] = backgrounds[cid]["gm"]

with open(r'c:\Users\Velha\PycharmProjects\rpg-campaign-dashboard\data\characters.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

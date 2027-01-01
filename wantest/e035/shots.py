STYLE = ("Horizontal 16:9 dark 2D graphic-novel cartoon illustration, thick clean outlines, cinematic lighting, "
         "deep teal, mangrove green and black palette with a single yellow-amber accent, Colombian Pacific coast setting. "
         "No text, no letters, no numbers, no logos, no watermark. Scene: ")
JAI = "Jairo, a 45-year-old Afro-Colombian boat pilot, dark skin, short black hair with a little grey, thin beard, faded blue t-shirt, rubber boots"
SEB = "Sebastián, a 9-year-old Afro-Colombian boy, dark skin, short curly black hair, red t-shirt and shorts, barefoot"
MAR = "Marleny, a 40-year-old Afro-Colombian woman, dark skin, black hair tied in a colorful headscarf, bright yellow cotton dress"
PET = "mamá Petrona, a very old Afro-Colombian woman over 90, dark wrinkled skin, white hair in small braids, white head wrap, long white dress, rosary in her hand"
TUN = "a false copy of Marleny in her yellow dress, her face stiff and slightly wrong like a badly fitted mask, one normal leg and the other leg thin, black and twisted like an old wooden stick"
GUA = "the stilt-house village of Guapi on the Colombian Pacific coast, wooden houses on tall stilts over dark river water, mangroves around, canoes and motorboats"
MAN = "a dense dark mangrove swamp with tangled arched roots over shiny grey mud, narrow water channels"
SHOTS = [
 ('a01', 'Mi hijo salió corriendo', .5, f"{SEB} running barefoot from a stilt house toward a dark mangrove forest at dusk, seen from behind, mud splashing."),
 ('a02', 'Pero su mamá estaba conmigo', .5, f"{MAR} and {JAI} in a humble wooden kitchen with a wood stove, both frozen, staring toward an open window, yellow lamp light."),
 ('a03', 'Y afuera, esa voz', .5, f"{MAN} at night, a faint yellow dress half hidden among the roots, mist, ominous."),
 ('b01', 'Esta noche, en Cuentos', .5, f"Wide view of {GUA} at dusk, orange and teal sky, still water reflecting the houses."),
 ('b02', 'Me llamo Jairo', .5, f"{JAI} standing at the back of a small wooden motorboat on a wide dark river, hand on the outboard motor, calm serious face."),
 ('b03', 'donde el Pacífico se mete', .5, f"Aerial-style view of a wide dark river delta opening into the Pacific ocean between endless mangrove forests, clouds."),
 ('b05', 'Las casas están paradas sobre pilotes', .5, f"Close view of wooden stilts under a house with dark tide water flowing underneath, dim light between the planks, eerie."),
 ('b06', 'En Guapi uno crece oyendo marimba', .5, f"Afro-Colombian musicians playing a wooden marimba de chonta and drums on a wooden porch at night, lanterns, joyful."),
 ('b07', 'Y crece también oyendo de la Tunda', .5, f"Old people telling stories to wide-eyed children on a wooden porch at night, a kerosene lamp, the dark mangrove behind."),
 ('b08', 'Los viejos dicen que vive', .5, f"Deep inside {MAN}, thick mist, a shadowy crouching female silhouette among the roots, glowing faint eyes."),
 ('b09', 'Que tiene una pierna normal', .5, f"Close-up of a muddy ground in the mangrove: one bare human foot and beside it a thin black twisted wooden stick-like leg, eerie."),
 ('b10', 'tomar la cara y la voz', .5, f"A pale mask-like face of a kind mother floating in the dark between mangrove roots, smiling unnaturally, ominous."),
 ('c01', 'Dicen que al niño que se lleva', .5, f"A child sitting in the mud of the mangrove at night, dazed, holding raw grey shrimp in his hands, a dark shape behind him."),
 ('c03', 'Yo me reía de eso', .5, f"{JAI} laughing while steering his motorboat at night through a narrow estuary, a flashlight on the bow."),
 ('c04', 'Mi hijo se llama Sebastián', .5, f"{SEB} playing with a small wooden toy boat on a dock, smiling, sunny afternoon, stilt houses behind."),
 ('c05', 'Mi mujer se llama Marleny', .5, f"{MAR} selling fresh fish on a wooden dock in the morning, baskets of fish, boats behind, bright light."),
 ('c06', 'Con nosotros vivía mi abuela', .5, f"{PET} sitting in a wooden rocking chair on a porch, singing with eyes closed, candles nearby."),
 ('d01', 'Un jueves por la tarde', .5, f"{SEB} entering a wooden kitchen happily, pointing back toward the window and the mangroves, afternoon light."),
 ('d02', 'le había mostrado un canasto', .5, f"At the edge of the mangrove, a woman's arm in a yellow sleeve holding out a woven basket full of raw shrimp, face hidden by roots."),
 ('d03', 'Pero tu mamá no ha salido', .5, f"{JAI} in the kitchen frowning, speaking to {SEB}, puzzled."),
 ('d04', 'Marleny estaba picando cebolla', .5, f"{MAR} at the wood stove frozen with a kitchen knife and onion in her hands, turning pale, looking at her son."),
 ('d06', 'Mamá Petrona estaba sentada', .5, f"{PET} in the rocking chair in the corner of the dim kitchen, silent, eyes narrowed, holding her rosary."),
 ('d07', 'la encontré en el corredor', .5, f"{PET} standing on a dark wooden corridor at night looking toward the black mangroves, rosary in hand, moonlight."),
 ('d08', 'Y me hizo colgar una cruz', .5, f"{JAI} hanging a cross woven from palm leaves on a wooden window frame at night, a child sleeping in the room."),
 ('e01', 'Dos días después, Sebastián', .5, f"An empty child's bedroom with the window wide open to the mangroves, the palm cross lying on the floor, late afternoon."),
 ('e04', 'había huellas pequeñitas', .5, f"Close-up of small child footprints in the grey mud leading toward the mangroves."),
 ('e05', 'Y la otra… un hueco redondo', .5, f"Close-up in the mud: a large bare footprint next to a trail of small round holes like a stick was used to walk, beside child footprints, ominous."),
 ('e06', 'La gente del barrio se reunió', .5, f"Villagers gathering on the wooden walkways between stilt houses, men with machetes and flashlights, worried faces, dusk."),
 ('e07', 'Las mujeres trajeron el bombo', .5, f"Afro-Colombian women carrying a big bombo drum, cununo drums and guasá shakers on the dock, determined."),
 ('e08', 'pidió que la subieran a la lancha', .5, f"Two men helping {PET} into a wooden motorboat at dusk, she raises her hand and speaks with authority."),
 ('f01', 'Nos metimos al estero', .5, f"Several motorboats full of people entering a dark mangrove estuary at nightfall, flashlights, drums playing."),
 ('f02', 'mamá Petrona cantaba un alabao', .5, f"{PET} singing loudly in the boat at night, eyes closed, face lit by a flashlight, mist on the water."),
 ('f04', 'el motor se apagó solo', .5, f"{JAI} pulling the starter cord of a dead outboard motor at night, the boat drifting on perfectly still black water."),
 ('f05', 'Y entonces oí, entre los mangles', .5, f"Dark mangrove roots at night with a faint yellow glow deep inside, as if someone were calling, eerie mist."),
 ('f06', 'Marleny iba sentada detrás', .5, f"{MAR} sitting at the back of the boat, terrified, hand over her mouth, flashlight light on her face."),
 ('f07', 'Allí estaba Sebastián', .5, f"{SEB} sitting on the mud among mangrove roots at night, mouth full, staring forward without blinking, lit by a flashlight."),
 ('f08', 'había una mujer con el vestido', .5, f"{TUN}, crouching among the mangrove roots behind the boy, only partly lit, yellow dress glowing in the flashlight beam."),
 ('f09', 'se le veía una normal', .5, f"Close-up under a yellow dress hem in the mud: one normal human leg and one thin black twisted stick-like leg."),
 ('g01', 'La mujer me sonrió', .5, f"Close-up of {TUN} smiling too widely with the copied face, stroking the boy's head with a long hand, eerie."),
 ('g02', 'Mamá Petrona se puso de pie', .5, f"{PET} standing up in the boat at night, singing with all her strength, the drummers behind her playing hard."),
 ('g03', 'Y mi abuela le echó agua bendita', .5, f"{PET}'s old hand throwing holy water from a small old glass bottle toward the mangroves, drops shining in the flashlight."),
 ('g04', 'La cosa soltó un chillido', .5, f"The copied face peeling away like a plantain skin, revealing only mud and roots beneath, the creature screaming, horror."),
 ('g05', 'se metió en el monte cojeando', .5, f"A dark limping figure in a yellow dress fleeing deep into the mangrove, leaning on its stick leg, seen from behind."),
 ('g06', 'Yo me tiré al barro', .5, f"{JAI} waist-deep in the mud pulling {SEB} into his arms at night, flashlights on them, dramatic."),
 ('g07', 'En la mano apretaba', .5, f"Close-up of a child's muddy hand clenching a handful of live grey shrimp, flashlight light."),
 ('h01', 'Sebastián duró tres semanas', .5, f"{SEB} sitting silently by a window of the stilt house, staring at the mangroves, grey daylight."),
 ('h03', 'el niño miró a Marleny', .5, f"{SEB} at the breakfast table looking at {MAR} and smiling, she cries with joy, {JAI} beside them, morning light."),
 ('h04', 'Mamá Petrona murió ese mismo año', .5, f"A night wake in a wooden house: women singing alabaos around a coffin with candles, white cloths."),
 ('h05', 'Sebastián ya tiene doce años', .5, f"A 12-year-old Afro-Colombian boy playing football on a grey sand beach at sunset, palm trees."),
 ('h06', 'se asoma a la ventana', .5, f"The boy at night looking out of a window with a palm cross, calm face, the dark mangrove outside."),
 ('h07', 'Y Marleny está acostada', .5, f"{MAR} asleep in bed beside {JAI}, who lies awake with open eyes in the dark, moonlight through the window."),
 ('h08', 'Usted, si un día alguien', .5, f"{MAN} at night, a yellow dress faintly visible far away among the roots, a hand beckoning, mist."),
]

#!/usr/bin/env python3
## The Veritas - the armour of Earth's history, as the realm knows it.
##
## One list holds every armour: where it comes from, what it is, its variations, its class (which
## sets its guard, weight and the Codex's material laws), any traits, which people make it, and how
## an armourer learns it. Run it to write armour_codex.md, the Codex's Armour tab.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILIES = [
    ("cloth", "Cloth, padding, paper and silk", "Armour of layered or quilted fabric: the oldest, cheapest and quietest, and the layer worn under every harder armour."),
    ("hide", "Hide, leather, horn, bone and wood", "Armour of what animals and trees give: boiled leather, hide, horn scales, bone plates, wooden slats."),
    ("scale", "Scale, lamellar, laminar and brigandine", "Many small plates, sewn, laced, riveted or hidden inside cloth: the armour of most of history's soldiers."),
    ("mail", "Mail", "Rings of iron linked into a flexible shirt; four rings through each one, riveted shut."),
    ("mailplate", "Mail and plate together", "Mail reinforced with plates: the transition to plate in Europe, and a lasting style from Russia to India."),
    ("plate", "Plate", "Shaped plates of bronze or iron covering the body: from the bronze cuirass of Greece to the full harness of the 15th century."),
    ("japan", "Armour of Japan", "Lamellar laced with silk, then plate: armour made for archery from the saddle, then for the gun."),
    ("helms", "Helmets", "The helm piece: every head armour from boar's tusks to the steel helmet."),
    ("shields", "Shields", "From wicker to steel. Each falls into the Codex's buckler, round or tower class."),
    ("barding", "Armour for mounts", "Barding for horses, and for the realm's greater beasts."),
    ("modern", "Armour of the modern age", "Armour of the gun and the factory, and protective suits, made once guns and electricity are known."),
]

# The armour classes: guard and weight for a full set (helm, body, arms, legs), and the Codex's laws
CLASSES = {
    "padded":   ("Cloth and padding", "20%", "6 kg", "neutral", "Quiet", "Warm"),
    "paper":    ("Paper and silk", "16%", "3 kg", "neutral", "Quiet", "Cool"),
    "leather":  ("Leather", "24%", "7 kg", "neutral", "Quiet", "Fair"),
    "hide":     ("Hide, horn, bone and wood", "26%", "10 kg", "neutral", "Creaks", "Fair"),
    "scale":    ("Scale and lamellar", "32%", "14 kg", "metal", "Rattles", "Fair"),
    "brig":     ("Brigandine and laminar", "40%", "16 kg", "metal", "Quiet: the plates are inside cloth", "Fair"),
    "mail":     ("Mail", "36%", "19 kg", "metal", "Clinks", "Cold"),
    "mailplate":("Mail and plate", "44%", "22 kg", "metal", "Clinks", "Cold"),
    "plate":    ("Plate", "52%", "30 kg", "metal", "Clanks", "Cold"),
    "bronze":   ("Bronze plate", "47%", "30 kg", "bronze", "Clanks", "Cold"),
    "special":  ("Special (see traits)", "As stated", "As stated", "as stated", "As stated", "As stated"),
}

TRAITS = {
    "quiet":     ("Quiet", "Makes no more noise than leather, whatever it is made of."),
    "hidden":    ("Hidden", "Worn under ordinary clothes; others cannot see it is there."),
    "arrow":     ("Arrow-proof", "A third less harm from arrows and bolts."),
    "shot":      ("Shot-proof", "A third less harm from bullets. Proofed by a test shot at the forge, whose dent it keeps."),
    "rider":     ("Rider's", "Costs no stamina while mounted."),
    "visor":     ("Closed visor", "Guards 2% more, but narrows the view: the screen's edges darken."),
    "rustless":  ("Never rusts", "Bronze, horn, bone or lacquer: untouched by rust; still decays by the Codex's laws."),
    "dazzle":    ("Dazzling", "Polished plates flash in sunlight: the wearer is seen from far, and a foe who looks at them in direct sun is dazzled for a second."),
    "folding":   ("Folding", "Folds small: carried in a pack, it takes a third of the room."),
    "tourney":   ("Tourney", "Built for the joust: it reaches the 60% cap, but walking in it costs double stamina and its wearer cannot run."),
    "ceremony":  ("Ceremony", "Armour of rank: worth twice its metal, and marks its wearer as a leader to all who see it."),
    "standing":  ("Standing", "A shield that stands on its own: set down, it is cover for one archer or gunner."),
    "sickness":  ("Plague-proof", "Halves the chance of catching a sickness."),
    "underwater":("Underwater", "Lets its wearer walk and breathe on the sea floor, fed by a pump or a tank."),
    "insulated": ("Insulated", "Proof against electric shock."),
    "leaded":    ("Leaded", "Spells strike its wearer at half harm; its wearer cannot cast at all; lead slowly poisons over real weeks of wear."),
    "lantern":   ("Lantern", "A lantern behind a shutter: opened, it dazzles the foe in front for a second."),
    "underlayer":("Underlayer", "Worn beneath mail or plate, it adds 4% to the set's guard, never past the 60% cap."),
    "beast":     ("For great beasts", "Fits the realm's greater beasts of burden and war rather than horses."),
}

A = []


def armour(name, fam, origin, desc, variations, piece, cls, make, land, learn, traits=(), aka="", note=""):
    A.append(dict(name=name, fam=fam, origin=origin, desc=desc, variations=variations, piece=piece, cls=cls, make=make,
                  land=land, learn=learn, traits=list(traits), aka=aka, note=note))


# ---------------------------------------------------------------- cloth, padding, paper and silk
armour("Linothorax", "cloth", "Ancient Greece, 6th to 4th centuries BC", "A body armour of many layers of linen glued or stitched together, with shoulder flaps and a skirt of strips (pteruges).", ["Plain linen linothorax", "Linothorax with bronze scales at the waist"], "Body", "padded", "skyborn", "The Skyborn's light armour", "people", ["quiet"])
armour("Gambeson", "cloth", "Europe, 10th to 17th centuries", "A quilted coat of layered linen or wool stuffed with tow, worn alone by poorer soldiers or under mail and plate by knights.", ["Aketon, worn under mail", "Arming doublet, with points to tie plate to", "Padded jack, worn alone", "Padded coif and leggings"], "Body, arms", "padded", "unkindled", "Every soldier's first armour", "all", ["quiet", "underlayer"])
armour("Ichcahuipilli", "cloth", "The Mexica (Aztecs)", "Quilted cotton armour two fingers thick, soaked in brine so that the salt stiffens it; Spanish soldiers took it up in place of their own steel.", ["Sleeveless vest", "Full suit (tlahuiztli) worn over it by elite warriors"], "Body", "padded", "firebrands", "The Firebrands' cotton armour", "people", ["arrow", "quiet"])
armour("Chihal-qad", "cloth", "India and Persia", "The 'coat of forty mantles': a long, heavily padded fabric coat, often of velvet over quilted layers.", ["Plain padded chihal-qad", "Coat of a thousand nails, studded with brass-headed rivets"], "Body, arms", "padded", "unkindled", "The desert's padded coat", "people", ["quiet"])
armour("Paper armour (zhijia)", "cloth", "China, Tang to Ming dynasties", "Armour of many layers of soft paper pressed and stitched, sometimes over silk, light and surprisingly hard to pierce; warm in winter and still protective when wet.", ["Paper coat for infantry", "Paper armour for sailors, which floats"], "Body, arms", "paper", "skyborn", "The Skyborn's paper armour", "people", ["arrow", "quiet"])
armour("Silk shirt", "cloth", "The Mongols and the steppe", "A tight shirt of raw silk worn under armour: an arrow that pierces the armour drives the silk into the wound without tearing it, so the arrow can be drawn out by pulling the silk.", ["Raw silk undershirt", "Jungle silk shirt of the realm, which also turns knife-points"], "Body", "paper", "rimeborn", "The Rimeborn riders' undershirt", "people", ["underlayer", "hidden"])

# ---------------------------------------------------------------- hide, leather, horn, bone and wood
armour("Hide armour", "hide", "Peoples on every continent, from the earliest times", "Thick rawhide, cut and laced into a shirt, cape or skirt.", ["Rawhide shirt", "Hide cape", "Elk-hide armour of the northern plains", "Hippopotamus-hide armour of the Nile"], "Body, arms, legs", "hide", "unkindled", "Known to every armourer", "all")
armour("Cuir bouilli", "hide", "Europe, 13th to 15th centuries", "Leather boiled or soaked in hot wax and moulded while soft, drying hard as horn: cheap plates for the body, arms and legs.", ["Breastplates", "Greaves and vambraces", "Moulded helmets"], "Body, arms, legs", "leather", "unkindled", "Known to every armourer", "all", ["quiet"])
armour("Buff coat", "hide", "Europe, 17th century", "A long coat of thick ox-hide leather, worn by horsemen, that turns a sword cut; often worn under a breast and back plate.", ["Sleeved buff coat", "Sleeveless buff jerkin"], "Body, arms", "leather", "unkindled", "Every rider's coat", "all", ["rider", "quiet"])
armour("Rhinoceros-hide armour", "hide", "China, Warring States period", "Lacquered plates of rhinoceros hide, laced together; the finest armour of ancient China.", ["Rhinoceros-hide lamellar", "Buffalo-hide armour, its cheaper cousin"], "Body, arms", "hide", "rootkin", "Found in the oldest tombs", "tomb", ["rustless"])
armour("Crocodile-skin armour", "hide", "Roman Egypt", "A suit and helmet made from the skin of a crocodile, worn in the rites of the crocodile god and perhaps in war.", ["Crocodile-skin cuirass", "Crocodile-skin helmet"], "Body, helm", "hide", "tidefolk", "The Tidefolk's river armour", "people", ["rustless", "ceremony"])
armour("Leather lamellar", "hide", "The Mongols and the steppe peoples", "Small plates of hardened, lacquered leather laced into rows: light enough for a horse archer.", ["Mongol leather lamellar", "Tibetan leather lamellar"], "Body, arms", "hide", "rimeborn", "The Rimeborn riders' armour", "people", ["rider"])
armour("Horn scale armour", "hide", "The Sarmatians", "Scales cut from horses' hooves, sewn overlapping like a fish's scales; described by Pausanias.", ["Hoof-scale shirt"], "Body", "hide", "rimeborn", "Found in steppe tombs", "tomb", ["rustless"])
armour("Wooden armour (slat and rod)", "hide", "The Tlingit and peoples of the Pacific north-west", "Slats and rods of hard wood bound with sinew over a moose-hide tunic, with a carved wooden helmet and a wooden collar.", ["Slat armour", "Rod armour", "Carved wooden helmet and collar"], "Body, helm", "hide", "rootkin", "The Rootkin's wooden armour", "people", ["rustless"])
armour("Bone and ivory armour", "hide", "The Chukchi and Arctic peoples", "Plates of bone, ivory or baleen laced into a body armour, with a high back-board that shields the head.", ["Bone-plate armour", "Ivory-plate armour", "Sealskin armour with bone plates"], "Body", "hide", "rimeborn", "The Rimeborn's frost armour", "people", ["rustless"])
armour("Coconut-fibre armour", "hide", "Kiribati", "Thick woven coconut-fibre armour that covers the whole body, with a helmet made of a dried pufferfish.", ["Coconut-fibre suit", "Pufferfish helmet", "Armour woven with human hair"], "Full", "hide", "tidefolk", "The Tidefolk islanders' armour", "people", ["rustless"])

# ---------------------------------------------------------------- scale, lamellar, laminar, brigandine
armour("Scale armour", "scale", "Egypt, Assyria, Scythia and Rome", "Small plates of bronze or iron sewn overlapping onto a backing, like the scales of a fish.", ["Egyptian bronze scale", "Scythian scale", "Roman lorica squamata", "Sassanid scale"], "Body, arms", "scale", "unkindled", "Known to every armourer", "all")
armour("Lamellar", "scale", "From the steppe to Byzantium, Tibet, Korea and Japan", "Small plates (lamellae) laced to each other in rows, without a backing, so the armour holds its own shape.", ["Byzantine klibanion", "Mongol iron lamellar", "Tibetan lamellar", "Korean lamellar"], "Body, arms", "scale", "rimeborn", "The Rimeborn riders' iron armour", "people", ["rider"])
armour("Mountain-pattern armour", "scale", "China, Tang and Song dynasties", "Interlocking iron plates shaped like the Chinese character for mountain, fitting together with no lacing at all; how it was made is still argued.", ["Shan wen jia", "Gilded officers' mountain armour"], "Body", "scale", "skyborn", "Found in the deepest Skyborn tombs", "tomb")
armour("Mingguang armour", "scale", "China, from the Northern and Southern dynasties to the Tang", "'Bright light' armour: lamellar with two great polished metal discs on the chest and back that flash in the sun.", ["Tang mingguang", "Gilded generals' mingguang"], "Body", "scale", "skyborn", "The Skyborn generals' armour", "tomb", ["dazzle"])
armour("Lorica segmentata", "scale", "Rome, 1st to 3rd centuries", "Bands of iron laminated over the body and shoulders and held by leather straps inside: strong and light for its strength.", ["Kalkriese pattern", "Corbridge pattern", "Newstead pattern"], "Body", "brig", "unkindled", "Every legion's armour", "all")
armour("Splinted armour", "scale", "Byzantium, the Vendel-era north and medieval Europe", "Long, narrow strips of iron riveted to leather or cloth to guard the arms and legs.", ["Splinted vambraces and greaves", "Valsgärde splinted arms"], "Arms, legs", "brig", "rimeborn", "The Rimeborn's limb armour", "people")
armour("Brigandine", "scale", "Europe, 14th to 16th centuries", "Small plates riveted inside a cloth or leather jacket, the rivet heads showing on the outside: plate armour hidden in a coat.", ["Coat of plates, its 13th-century ancestor", "Jack of plates, small plates laced into canvas", "Velvet-covered brigandines of lords"], "Body", "brig", "unkindled", "Known to every armourer", "all", ["quiet"])
armour("Dingjia and dujeong-gap", "scale", "China and Korea", "East Asian brigandines: plates riveted inside cloth, studded with brass, worn in long coats.", ["Chinese dingjia", "Korean dujeong-gap", "Mianjia, padded cotton with hidden plates"], "Body, arms", "brig", "skyborn", "The Skyborn's studded coat", "people", ["quiet"])
armour("Kikko", "scale", "Japan and China", "Small hexagonal plates of iron or hardened leather sewn between layers of cloth, like a tortoise's shell.", ["Kikko jacket", "Kikko hood", "Kikko sleeves"], "Body, arms, helm", "brig", "duskbound", "The Duskbound's hidden plates", "people", ["hidden", "quiet"])
armour("Mirror armour (chahar-aina)", "scale", "Persia, India and Central Asia", "Four polished plates ('four mirrors') strapped over mail on the chest, back and sides.", ["Persian chahar-aina", "Indian char-aina", "Ottoman krug"], "Body", "mailplate", "unkindled", "The desert's mirror armour", "people", ["dazzle"])

# ---------------------------------------------------------------- mail
armour("Mail shirt", "mail", "The Celts, from about the 4th century BC, then everywhere", "A shirt of iron rings, each linked through four others and riveted shut.", ["Byrnie", "Haubergeon, waist-length", "Riveted, butted and welded mail"], "Body", "mail", "unkindled", "Known to every armourer", "all")
armour("Hauberk", "mail", "Europe, 11th to 13th centuries", "A long mail coat to the knees, with sleeves and a hood, worn with mail leggings and mittens: the knight's armour before plate.", ["Mail coif", "Mail chausses", "Mail mittens (mufflers)", "Hauberk with a ventail across the face"], "Full", "mail", "unkindled", "Known to every armourer", "all")
armour("Lorica hamata", "mail", "Rome, 3rd century BC to 4th century AD", "The Roman legion's mail shirt, with doubled mail over the shoulders.", ["Republican hamata", "Auxiliary hamata", "Lorica plumata, with scales like feathers over the mail"], "Body", "mail", "unkindled", "Every legion's mail", "all")
armour("Kusari", "mail", "Japan", "Japanese mail of small round and oval rings sewn onto cloth, light and flexible, often worn hidden under clothes.", ["Kusari katabira, a mail jacket", "Kusari hood", "Kusari gloves and leggings"], "Body, arms, legs", "mail", "duskbound", "The Duskbound's hidden mail", "people", ["hidden"])

# ---------------------------------------------------------------- mail and plate
armour("Transitional armour", "mailplate", "Europe, 13th and 14th centuries", "Mail worn with growing pieces of plate: a coat of plates, plate greaves and vambraces, a bascinet.", ["Early transitional harness", "Late transitional harness"], "Full", "mailplate", "unkindled", "Known to every armourer", "all")
armour("Bekhter", "mailplate", "Russia, Persia and the Ottoman lands", "Mail with rows of small horizontal plates woven in over the chest and back.", ["Russian bekhter", "Persian bekhter"], "Body", "mailplate", "rimeborn", "The Rimeborn's plated mail", "people")
armour("Yushman", "mailplate", "Russia and the Ottoman lands", "Mail with larger horizontal plates set in front and back.", ["Russian yushman", "Ottoman forms"], "Body", "mailplate", "rimeborn", "The Rimeborn's plated mail", "people")
armour("Zirah bagtar and kalantar", "mailplate", "The Mughals, Persia and the Ottomans", "Indo-Persian mail-and-plate coats: rows of plates joined by mail.", ["Zirah bagtar", "Kalantar", "Coat with a mail hood"], "Body", "mailplate", "unkindled", "The desert's plated coat", "people")
armour("Moro armour (baju lamina)", "mailplate", "The southern Philippines", "Plates of carabao horn or metal joined by rings of mail, with a helmet modelled on the Spanish morion. In the realm its brass plates are made in bronze, since copper is not used for armour.", ["Horn-plate baju lamina", "Bronze-plate baju lamina"], "Body, helm", "mailplate", "tidefolk", "The Tidefolk raiders' armour", "people", ["rustless"])

# ---------------------------------------------------------------- plate
armour("Dendra panoply", "plate", "Mycenaean Greece, about 1400 BC", "The oldest known full plate armour: bronze bands enclosing the body down to the knees, with a boar's-tusk helmet.", ["The Dendra find", "Bronze greaves"], "Full", "bronze", "skyborn", "Found in the oldest Skyborn tombs", "tomb", ["rustless"])
armour("Bronze cuirass", "plate", "Greece, Etruria and Rome", "A bronze breast and back plate, first bell-shaped, later hammered to the shape of a muscled body.", ["Bell cuirass", "Muscle cuirass (thorax)", "Etruscan cuirass", "Roman officers' muscle cuirass"], "Body", "bronze", "skyborn", "The Skyborn's bronze armour", "people", ["rustless"])
armour("Gothic plate", "plate", "The German lands, 15th century", "Full plate of slender, pointed, fluted pieces, with long sabatons and a sallet: the most graceful harness of the age.", ["Gothic field armour", "Gothic armour for the horse"], "Full", "plate", "duskbound", "The Duskbound's harness", "people")
armour("Milanese plate", "plate", "Italy, 15th century", "Full plate of smooth, rounded pieces, with a great left pauldron and an armet: built to turn blows away.", ["Milanese field harness", "Export harnesses made for foreign knights"], "Full", "plate", "skyborn", "The Skyborn's harness", "people")
armour("Maximilian armour", "plate", "The German lands, early 16th century", "Full plate fluted all over in parallel ridges that stiffen it without weight, with broad 'bear's paw' sabatons.", ["Fluted Maximilian harness", "Plain-surfaced Maximilian harness"], "Full", "plate", "firebrands", "The Firebrands' harness", "people")
armour("Greenwich armour", "plate", "England's royal workshops, 16th century", "Royal armour, etched and gilded, made in garnitures that could be refitted for war, the tilt or the tourney.", ["Field garniture", "Tilting garniture", "Etched and gilded royal harness"], "Full", "plate", "unkindled", "A kingdom's armour", "tomb", ["ceremony"])
armour("Jousting armour", "plate", "Europe, 15th and 16th centuries", "Armour for the joust alone: very heavy, its left side reinforced, its helm bolted to the breastplate with a frog-mouthed slit.", ["Stechzeug", "Rennzeug", "Frog-mouth helm"], "Full", "plate", "unkindled", "Worn only at tourneys", "people", ["tourney", "visor"])
armour("Half-armour", "plate", "Europe, 16th and 17th centuries", "Breast and back plates, a gorget, tassets over the thighs and an open helmet, for pikemen and foot soldiers.", ["Pikeman's armour", "Munition armour, made in thousands", "Corslet", "Anime, of overlapping bands"], "Body, helm", "plate", "unkindled", "Known to every armourer", "all")
armour("Cuirassier armour", "plate", "Europe, 17th century", "Three-quarter plate down to the knees, with a closed helmet, worn by heavy cavalry over a buff coat; its breastplate proofed against pistols.", ["Three-quarter armour", "Pappenheim cuirassier armour"], "Full", "plate", "rimeborn", "The Rimeborn heavy riders' armour", "people", ["rider", "shot"])
armour("Winged hussar armour", "plate", "Poland, 16th to 18th centuries", "A breastplate, back and arms of plate, a leopard skin over the shoulder, and wooden frames set with feathers rising from the back.", ["Hussar armour with wings", "Officers' gilded hussar armour"], "Body, arms", "plate", "skyborn", "The winged Skyborn riders' armour", "people", ["rider"])
armour("Cavalry cuirass", "plate", "Europe, 18th and 19th centuries", "A breast and back plate of steel, worn by cuirassier regiments into the Napoleonic wars.", ["French cuirassier's cuirass", "Carabinier's brass-faced cuirass, made in bronze in the realm"], "Body", "plate", "unkindled", "Known to every armourer", "all", ["rider", "shot"])

# ---------------------------------------------------------------- Japan
armour("Ō-yoroi", "japan", "Japan, 10th to 14th centuries", "The 'great armour' of the mounted archer: boxy lamellar laced in coloured silk, with great shoulder boards and a long skirt.", ["Ō-yoroi with red, blue or white lacing", "Shrine-kept ō-yoroi"], "Full", "scale", "skyborn", "The Skyborn riders' great armour", "people", ["rider", "rustless"])
armour("Dō-maru and haramaki", "japan", "Japan, 11th to 16th centuries", "Lighter lamellar body armour wrapped round the torso, closing at the side (dō-maru) or the back (haramaki), for fighting on foot.", ["Dō-maru", "Haramaki", "Hara-ate, front only"], "Body", "scale", "skyborn", "The Skyborn's foot armour", "people", ["rustless"])
armour("Tōsei gusoku", "japan", "Japan, 16th and 17th centuries", "'Modern armour': solid plate cuirasses and plate pieces, made to stand up to the musket; some cuirasses carry a bullet dent as proof.", ["Okegawa-dō, of riveted plates", "Hotoke-dō, smooth", "Nanban-dō, from a European breastplate"], "Full", "plate", "skyborn", "The Skyborn's later armour", "people", ["shot"])
armour("Tatami gusoku", "japan", "Japan", "Folding armour of kikko plates or kusari mail on cloth, carried folded by foot soldiers.", ["Tatami dō", "Folding helmet (chōchin kabuto)"], "Full", "brig", "duskbound", "The Duskbound's folding armour", "people", ["folding", "quiet"])

# ---------------------------------------------------------------- helmets
armour("Boar's-tusk helmet", "helms", "Mycenaean Greece", "A leather cap covered in rows of split boar's tusks, as Homer describes; it took the tusks of thirty to forty boars.", ["Mycenaean tusk helmet", "Tusk helmet with cheek-guards"], "Helm", "hide", "rootkin", "Found in the oldest tombs", "tomb", ["rustless"])
armour("Greek bronze helmets", "helms", "Ancient Greece", "Helmets beaten from a single sheet of bronze, many with cheek-pieces and a crest.", ["Corinthian, covering the whole face", "Attic", "Chalcidian", "Boeotian, open for riders", "Thracian (Phrygian)", "Pilos, a simple cone"], "Helm", "bronze", "skyborn", "The Skyborn's bronze helms", "people", ["rustless", "visor"])
armour("Roman helmets", "helms", "Rome", "The legionary's galea, with cheek-pieces, a neck-guard and a brow ridge.", ["Montefortino", "Coolus", "Imperial Gallic", "Imperial Italic", "Late Roman ridge helmet"], "Helm", "plate", "unkindled", "Every legion's helmet", "all")
armour("Spangenhelm", "helms", "Europe and the steppe, late antiquity to the early Middle Ages", "A conical helmet of plates riveted between metal bands, often with cheek-plates and a nose-guard.", ["Baldenheim spangenhelm", "Spangenhelm with mail neck-guard"], "Helm", "plate", "rimeborn", "Known to every armourer", "all")
armour("Vendel helmets", "helms", "Sweden and England, 6th to 8th centuries", "Crested helmets with eyebrows, face-masks or spectacle guards, decorated with pressed panels; the Sutton Hoo helmet among them.", ["Sutton Hoo helmet", "Valsgärde helmets", "Gjermundbu helmet, with spectacles"], "Helm", "plate", "rimeborn", "The Rimeborn chieftains' helms", "tomb", ["visor", "ceremony"])
armour("Nasal helm", "helms", "Europe, 10th to 13th centuries", "A conical helmet with a bar down over the nose, as worn at Hastings.", ["One-piece nasal helm", "Segmented nasal helm"], "Helm", "plate", "unkindled", "Known to every armourer", "all")
armour("Great helm", "helms", "Europe, 12th to 14th centuries", "A flat-topped cylinder enclosing the whole head, with eye-slits and breaths; later worn over a smaller helmet.", ["Early great helm", "Sugar-loaf helm", "Crested great helm"], "Helm", "plate", "unkindled", "Known to every armourer", "all", ["visor"])
armour("Bascinet", "helms", "Europe, 14th and 15th centuries", "A rounded, pointed helmet with a mail curtain (aventail) and, later, a pointed visor.", ["Open bascinet", "Houndskull bascinet with a snouted visor", "Great bascinet"], "Helm", "plate", "unkindled", "Known to every armourer", "all", ["visor"])
armour("Late medieval visored helmets", "helms", "Europe, 15th and 16th centuries", "The helmets of full plate: close-fitting, visored, hinged or pivoting.", ["Sallet, with a long tail, worn with a bevor", "Barbute, open-faced in a T or Y", "Armet", "Close helmet"], "Helm", "plate", "unkindled", "Known to every armourer", "people", ["visor"])
armour("Kettle hat", "helms", "Europe, 12th to 17th centuries", "A wide-brimmed iron hat, the foot soldier's helmet: the brim guards against blows from above.", ["Chapel de fer", "Eyeslot kettle hat", "Iron hat"], "Helm", "plate", "unkindled", "Known to every armourer", "all")
armour("Morion and cabasset", "helms", "Spain and Europe, 16th and 17th centuries", "Open helmets with a crest or a little stalk on top and a curving brim.", ["Comb morion", "Spanish morion", "Cabasset"], "Helm", "plate", "unkindled", "Known to every armourer", "all")
armour("Burgonet and lobster-tail pot", "helms", "Europe, 16th and 17th centuries", "Open cavalry helmets with a peak, cheek-pieces and a neck-guard of overlapping plates; the lobster-tail adds a sliding nose-bar.", ["Burgonet", "Zischägge (lobster-tail pot)", "Close burgonet"], "Helm", "plate", "rimeborn", "The Rimeborn riders' helm", "people", ["rider"])
armour("Kabuto", "helms", "Japan", "The Japanese helmet: a bowl of riveted plates, a neck-guard of lames, and often a face mask (menpō) and a great crest.", ["Hoshi kabuto, with standing rivets", "Suji kabuto, with ridges", "Kawari kabuto, of fantastic shapes", "Menpō face masks"], "Helm", "plate", "skyborn", "The Skyborn's helm", "people", ["visor"])
armour("Steppe and Indo-Persian helmets", "helms", "Persia, India, the Ottomans and the steppe", "Tall pointed helmets with mail curtains and sliding nose-bars.", ["Kulah khud, with plume holders", "Chichak", "Shishak", "Mongol helmet"], "Helm", "plate", "unkindled", "The desert riders' helm", "people")
armour("Steel helmets of the modern wars", "helms", "The 19th and 20th centuries", "Pressed steel helmets against shrapnel and falling debris.", ["Pickelhaube (leather, spiked)", "Brodie helmet", "Adrian helmet", "Stahlhelm"], "Helm", "plate", "unkindled", "Made once guns are known", "all")

# ---------------------------------------------------------------- shields
armour("Aspis (hoplon)", "shields", "Ancient Greece", "A great round shield of wood faced in bronze, carried on the forearm and gripped at the rim: the heart of the phalanx. Round class.", ["Bronze-faced aspis", "Argive shield with a painted device"], "Shield", "special", "skyborn", "The Skyborn's shield", "people")
armour("Scutum", "shields", "Rome", "The legionary's tall curved shield of layered wood, oval then rectangular, with a central iron boss. Tower class.", ["Oval republican scutum", "Rectangular imperial scutum"], "Shield", "special", "unkindled", "Every legion's shield", "all", ["standing"])
armour("Round shield", "shields", "The Viking north and many peoples", "A flat round shield of planks with a central iron boss, about 80 to 90 cm across. Round class.", ["Viking round shield", "Saxon shield", "Leather-faced shield"], "Shield", "special", "rimeborn", "Known to every armourer", "all")
armour("Kite shield", "shields", "Europe, 10th to 12th centuries", "A long shield, rounded at the top and pointed at the foot, guarding a rider's leg. Round class.", ["Norman kite shield", "Byzantine kite shield"], "Shield", "special", "unkindled", "Known to every armourer", "all", ["rider"])
armour("Heater shield", "shields", "Europe, 12th to 15th centuries", "The smaller, flat-topped knight's shield, shaped like a flat-iron, painted with its bearer's arms. Round class.", ["Heater", "Tilting targe, with a notch for the lance"], "Shield", "special", "unkindled", "Known to every armourer", "all")
armour("Pavise", "shields", "Europe, 14th and 15th centuries", "A great rectangular shield with a spine down the middle, set on the ground before crossbowmen while they reload. Tower class.", ["Standing pavise", "Hand pavise"], "Shield", "special", "unkindled", "Known to every armourer", "all", ["standing"])
armour("Buckler", "shields", "Europe and beyond", "A small fist shield held at arm's length to parry. Buckler class.", ["Round buckler", "Square buckler", "Buckler with a spike"], "Shield", "special", "unkindled", "Known to every armourer", "all")
armour("Targe", "shields", "Scotland", "A round shield of wood covered in leather and studded with brass nails, often with a spike in the boss. Round class.", ["Highland targe", "Targe with a central spike"], "Shield", "special", "rimeborn", "The Rimeborn's highland shield", "people")
armour("Rotella", "shields", "Italy and Spain, 16th century", "A round shield of steel carried by swordsmen and officers, sometimes proof against shot. Round class.", ["Rondache", "Proofed rotella"], "Shield", "special", "skyborn", "The Skyborn duellist's shield", "people", ["shot"])
armour("Adarga", "shields", "Moorish Spain and North Africa", "A heart-shaped double shield of layered hardened leather. Round class.", ["Moorish adarga", "Spanish light-horse adarga"], "Shield", "special", "unkindled", "The desert's leather shield", "people", ["rider"])
armour("Dhal", "shields", "India and Persia", "A round convex shield of steel or hide (rhinoceros or buffalo), with four bosses on its face. Round class.", ["Steel dhal", "Hide dhal", "Persian sipar"], "Shield", "special", "unkindled", "The desert's round shield", "people")
armour("Hide war shield", "shields", "Southern and eastern Africa", "A tall oval of cowhide on a wooden stave, light and strong. Tower class among the Zulu, round class among others.", ["Zulu isihlangu", "Maasai shield", "Small dancing shields"], "Shield", "special", "rootkin", "The Rootkin's hide shield", "people")
armour("Pelte", "shields", "Thrace", "A light crescent-shaped shield of wicker covered in hide, carried by peltasts. Buckler class.", ["Crescent pelte", "Round pelte"], "Shield", "special", "duskbound", "The Duskbound skirmisher's shield", "people")
armour("Mycenaean body shields", "shields", "Mycenaean Greece", "Great shields covering the whole body: the figure-of-eight shield and the tall tower shield of ox-hide. Tower class.", ["Figure-of-eight shield", "Mycenaean tower shield"], "Shield", "special", "skyborn", "Found in the oldest tombs", "tomb", ["standing"])
armour("Lantern shield", "shields", "Italy, 16th century", "A small round shield with a steel gauntlet, blades and spikes, and a hook for a lantern to blind an enemy at night. Buckler class.", ["Lantern shield with a sword blade", "Lantern shield with a gauntlet"], "Shield", "special", "duskbound", "The Duskbound's night shield", "tomb", ["lantern"])
armour("Mantlet", "shields", "Siege warfare everywhere", "A large wooden shield on wheels, pushed forward to cover besiegers. Tower class, and more.", ["Wheeled mantlet", "Hide-covered mantlet"], "Shield", "special", "unkindled", "Built at the siege workshop", "all", ["standing"])

# ---------------------------------------------------------------- mounts
armour("Cataphract barding", "barding", "Parthia, the Sassanids and Byzantium", "Scale or mail armour covering the whole horse, worn by heavily armoured lancers.", ["Scale barding", "Mail barding", "Sassanid clibanarius barding"], "Mount", "scale", "rimeborn", "The Rimeborn lancers' barding", "people")
armour("Medieval bard", "barding", "Europe, 14th to 16th centuries", "Plate for the horse: a chanfron for the face, a crinet for the neck, a peytral for the chest, and a crupper and flanchards behind.", ["Chanfron alone", "Full bard", "Mail bard"], "Mount", "plate", "unkindled", "Known to every armourer", "all")
armour("Caparison", "barding", "Europe and the Islamic world", "A cloth covering over the horse, often over its armour, painted or embroidered with its rider's arms.", ["Painted caparison", "Padded caparison"], "Mount", "padded", "unkindled", "Known to every armourer", "all", ["ceremony"])
armour("Lifidi", "barding", "The Kanuri of the Sahel", "Thick quilted cotton armour for horses, in bright colours, with a metal headpiece.", ["Quilted lifidi", "Lifidi with a brass head-piece, bronze in the realm"], "Mount", "padded", "unkindled", "The desert's horse armour", "people")
armour("Great-beast armour", "barding", "After the war-elephant armour of India and the Mughals", "Plates joined by mail over a great beast's head, flanks and trunk; in the realm, fitted to its greatest beasts of war.", ["Plate-and-mail beast armour", "Quilted beast armour"], "Mount", "mailplate", "firebrands", "The Firebrands' war-beast armour", "tomb", ["beast"])

# ---------------------------------------------------------------- modern
armour("Trench armour", "modern", "The First World War", "Heavy steel breastplates for sentries and raiders, against shrapnel and pistol fire.", ["Sappenpanzer", "Brewster body shield", "Steel face masks"], "Body", "plate", "unkindled", "Made once guns are known", "all", ["shot"])
armour("Bushranger's armour", "modern", "Australia, 1880", "Homemade armour of beaten plough mouldboards worn by Ned Kelly's gang: a cylindrical helmet with an eye-slit, a breastplate and a back. Proof against rifle fire, but the legs were bare.", ["The Kelly gang's suits"], "Body, helm", "plate", "unkindled", "Known to any smith", "all", ["shot", "visor"])
armour("Silk bullet vest", "modern", "Late 19th century", "Many layers of woven silk that stop a pistol bullet; the first soft body armour.", ["Zeglen vest", "Silk-lined coat"], "Body", "paper", "unkindled", "Made once guns are known, from jungle silk", "people", ["shot", "hidden"])
armour("Flak jacket", "modern", "The Second World War and after", "A sleeveless jacket of steel plates sewn into heavy cloth, against shrapnel.", ["Plated flak vest", "Flak apron"], "Body", "brig", "unkindled", "Made once guns are known", "all", ["shot"])
armour("Diving dress", "modern", "From the 19th century", "A watertight canvas-and-rubber suit with a metal helmet, weighted boots and air pumped down from above.", ["Standard diving dress", "Self-contained suit with an air tank"], "Full", "special", "tidefolk", "The Tidefolk's deep-water suit", "people", ["underwater", "insulated"])
armour("Rubber-lined suit", "modern", "The realm, once electricity is known", "Clothes lined with jungle rubber: the Codex's suit for working with electricity and handling live wires.", ["Engineer's coat", "Lineman's gloves and boots"], "Full", "leather", "rebuilt", "Worn by those who work with electricity", "all", ["insulated"])
armour("Plague doctor's dress", "modern", "Europe, 17th century", "A long waxed coat, gloves, a hat and a beaked mask filled with herbs, worn by physicians in time of plague.", ["Beaked mask", "Waxed coat"], "Full", "leather", "duskbound", "The Duskbound healers' dress", "people", ["sickness"])
armour("Leaded coat", "modern", "After the lead aprons of the 20th century", "A coat with sheets of lead sewn inside. In the realm, where lead dulls every spell, it is the mage-hunter's armour.", ["Lead apron", "Full leaded coat"], "Body", "special", "rebuilt", "Made once guns are known", "tomb", ["leaded"])


def to_markdown():
    out = []
    W = out.append
    W("# The Armour of the Realm")
    W("Every kind of armour Earth's history has known can be made in the realm: %d armours in %d families, from quilted linen to steel, with their variations. Each one belongs to an armour class from the Items tab, so it follows the Codex's laws for what it guards against, how much it weighs and how it sounds." % (len(A), len(FAMILIES)))
    W("## How armour works in the realm")
    W("**Four places.** Armour is worn on the head (helm), body, arms and legs; gauntlets, vambraces and pauldrons count as arms, greaves, cuisses and sabatons as legs. A full set is all four. **Guard** is the share of each blow it stops, before the material laws below, and **no armour stops more than 60% of a blow, however it is made, its ward runes and traits counted in**.")
    W("**Armour classes.** Every armour on this page belongs to a class; the class sets its guard and weight. Leather, mail, plate, bronze plate and starsteel keep the Items tab's numbers; the other classes fill the gaps between them.")
    rows = ["| Class | Guard, full set | Weight, full set | Noise | Warmth |", "| --- | --- | --- | --- | --- |"]
    for k, (n, g, w, law, noise, warm) in CLASSES.items():
        if k != "special":
            rows.append("| %s | %s | %s | %s | %s |" % (n, g, w, noise, warm))
    rows.append("| Starsteel | 57% | 15 kg | Clinks | Cold |")
    W("\n".join(rows))
    W("Each piece takes its share of a set's guard and weight in the same proportions as the Items tab's table: the body about half, the legs a fifth, the helm and arms the rest.")
    W("**What armour guards against.** The Codex's law of materials holds for every armour:")
    W("| Made of | Guards against | Against the other foe |\n| --- | --- | --- |\n"
      "| Iron (mail, scale, lamellar, brigandine plates, plate) | Players: their blades, arrows and guns | Monsters, at a quarter of its guard, as with weapons |\n"
      "| Silver (the realm's own: silver mail and silver plate) | Monsters | Players, at a quarter of its guard |\n"
      "| Silvered (iron with silver inlay) | Players and monsters alike, at 70% of its guard | |\n"
      "| Bronze | Players, as iron. Never rusts | Monsters, at a quarter |\n"
      "| Starsteel | Players and monsters alike, in full: it answers to no light and no day | |\n"
      "| Cloth, padding, paper, silk, leather, hide, horn, bone and wood | Players and monsters alike, at its own lower guard: such armour is neither iron nor silver, so the law does not divide it | |\n"
      "| Gold | Worn only for show: as leather, but heavy | |")
    W("Copper is not used for armour (the Codex's law); where an Earth armour used brass or copper, the realm's version is made in bronze. The leaded coat follows its own rule (below).")
    W("**Flow.** Iron or lead armour slows flow's refilling by a quarter for each full piece; silver, gold, bronze, starsteel and every non-metal armour do not. So mages wear padding, leather, silk, silver mail or bronze, and knights rarely cast.")
    W("**The body's burden.** Heavier armour costs stamina and speed in proportion to its weight. Metal armour conducts electricity; clinking armour can be heard from far off (the Codex's noise rules), while padding and leather are quiet; mail and plate are cold in the frost and hot in the desert, padding and furs are warm. Swimming in armour costs stamina, and heavy plate drags its wearer down.")
    W("**Layers.** Clothes are layered as the Codex says: an underlayer, armour over it, and a cloak or coat over all. Padded armour and silk worn as the underlayer beneath mail or plate add 4% to the set's guard, never past the cap.")
    W("**Wear and decay.** Armour has wear points like every item and is mended at the station that made it. By the laws of decay, iron rusts, leather, cloth and paper rot, and bronze, horn, bone and lacquer never rust but still decay with time.")
    W("**Runes.** Each piece of armour and each shield takes one ward rune (see The Runes).")
    W("**Where armour is made.** Padding, paper and silk at the tailor's table; leather, hide, horn and bone at the leatherworker's bench; plates at the forge and anvil; mail, lamellar, brigandine and the fitting of plate at the armourer's bench; shields at the workbench with an iron boss from the forge; barding at the armourer's bench.")
    W("**Learning an armour.** As with swords: some are known to every armourer, some are taught by armourers of their people, and some survive only as patterns found in the tombs. Each people's make gives its armour its colours.")
    W("**Shields.** Every shield falls into one of the Items tab's three classes: the **buckler** (blocks 50% of a blow, quick), the **round shield** (70%) or the **tower shield** (90%, stops arrows and shot, slow). A wooden or hide shield blocks players and monsters alike; an iron-faced one blocks players fully and monsters at a quarter, a silver-faced one the reverse. A shield's class is named in its entry.")
    W("**Traits.** Some armours have traits of their own:")
    W("| Trait | What it does |\n| --- | --- |\n" + "\n".join("| %s | %s |" % (v[0], v[1]) for v in TRAITS.values()))
    learn = {"all": "every armourer", "people": "its people", "tomb": "tombs"}
    makes = {"unkindled": "Unkindled", "rootkin": "Rootkin", "firebrands": "Firebrands", "tidefolk": "Tidefolk", "rimeborn": "Rimeborn",
             "skyborn": "Skyborn", "duskbound": "Duskbound", "rebuilt": "Rebuilt"}
    for fid, title, intro in FAMILIES:
        items = [a for a in A if a["fam"] == fid]
        W("## " + title)
        W(intro)
        lines = ["| Armour | From | What it is | Variations | Worn on, and class | Traits | In the realm |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for a in items:
            if a["piece"] == "Shield":
                worn = "Shield"
            elif a["cls"] == "special":
                worn = a["piece"] + "; special (see traits)"
            else:
                worn = a["piece"] + "; " + CLASSES[a["cls"]][0].lower()
            tr = ", ".join(TRAITS[t][0] for t in a["traits"]) or "None"
            land = "" if a["land"].startswith("Known to") else a["land"] + ". "
            lines.append("| **%s** | %s | %s | %s | %s | %s | %s%s make; learned from %s |" % (
                a["name"], a["origin"], a["desc"], " · ".join(a["variations"]), worn,
                tr, land, makes[a["make"]], learn[a["learn"]]))
        W("\n".join(lines))
    return "\n\n".join(out)


if __name__ == "__main__":
    md = to_markdown()
    open(os.path.join(HERE, "armour_codex.md"), "w").write(md)
    print(len(A), "armours,", len(md), "characters")

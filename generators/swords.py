#!/usr/bin/env python3
## The Veritas - the swords of Earth, as the realm knows them.
##
## One list holds every sword pattern: where it comes from on Earth, its shape and size, its
## variations, how it fights in the realm (its traits), which people forge it, how a smith
## learns it, and the numbers the Sword Forge uses to build it ("gen").
##
## Run:  python3 swords.py            writes swords.json (for the forge) and swords_codex.md
##
## The forge's shape numbers ("gen"): L blade length range in metres; w half the blade's width at
## the guard; grip length range; path th = how far the blade turns along its length (radians,
## positive bends back like a sabre, negative forward like a kopis), cs = where the turn begins,
## p = how sharply; prof = outline; tip = point shape; taper = where the point begins; edge =
## single or double; fuller = groove length; rc = unsharpened ricasso; prongs = extra points
## [where along, side, length, angle, width]; guard and gw = guard style and half width;
## pommel; wrap = grip binding; mat = blade material when it is not the smith's choice.
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILIES = [
    ("ancient", "Ancient and Bronze Age swords",
     "The first swords: bronze and early iron, from Egypt to China. Many are short, made for close fighting behind a shield, and several are hooked or sickle-shaped."),
    ("early", "Early medieval and Viking-age swords",
     "The long, straight, pattern-welded swords of the north and the single-edged seaxes that served as knife and sword at once."),
    ("knightly", "Knightly and late medieval swords",
     "Europe's swords of the armoured age: the cross-hilted arming sword, the longsword, the great two-handers, the cleavers and the armour-piercers."),
    ("renaissance", "Renaissance and early modern swords",
     "As armour fell away, hilts grew to guard the hand: swept, cupped, shelled and basketed hilts, and blades that thrust as much as they cut."),
    ("sabres", "Sabres of Europe and the steppe",
     "Curved, single-edged swords for cutting from the saddle, spread from the steppe across Europe and the Ottoman lands."),
    ("mideast", "Swords of the Middle East and North Africa",
     "From the deep-curved shamshir to the long straight swords of the Sahara."),
    ("africa", "Swords of Africa south of the Sahara",
     "Broad leaf blades, sickle swords and the great ceremonial blades of central Africa."),
    ("southasia", "Swords of South Asia",
     "The talwar and its kin, the gauntlet sword, the flexible whip sword, and forward-curved choppers."),
    ("china", "Swords of China",
     "The jian, the 'gentleman of weapons', and the dao in its many forms, from willow leaf to the great two-handed blades."),
    ("japan", "Swords of Japan",
     "Swords forged by folding and differential hardening, worn and drawn in their own way."),
    ("korea", "Swords of Korea",
     "From ring-pommelled swords of the Three Kingdoms to the hwando of the Joseon."),
    ("sea", "Swords of Southeast Asia and the Pacific",
     "Wavy, forked, leaf-shaped and tooth-edged blades of the islands, many doubling as tools in the jungle."),
    ("americas", "Swords of the Americas",
     "The obsidian-edged macuahuitl, and the machete that clears the jungle."),
    ("training", "Training and sport swords",
     "Blunt and wooden swords for learning to fight without killing."),
]

TRAITS = {
    "cut":        ("Cut", "Long slicing strokes; wounds on lightly armoured foes bleed for 5 seconds after."),
    "thrust":     ("Thrust", "The point finds gaps: thrusts ignore a third of mail and plate."),
    "hew":        ("Hew", "Weight forward in the blade: blows do a quarter more harm to shields, doors and wooden walls."),
    "draw":       ("Draw", "The first stroke straight from the scabbard comes half again as fast."),
    "mounted":    ("Mounted", "Made for the saddle: strikes from a moving mount do half again as much harm."),
    "hook":       ("Hook", "The curve catches a shield's rim or an enemy blade and pulls it aside, opening a guard for 1 second."),
    "bind":       ("Bind", "Hooks or a long cross-guard catch a blade in a bind: a successful parry can disarm."),
    "guarded":    ("Guarded hand", "The hilt cages the hand: the wielder cannot be disarmed, and hand wounds are halved."),
    "wave":       ("Wave", "A wavy edge: its wounds bleed twice as long and close slower under healing."),
    "flex":       ("Flex", "A whip of steel: a sweep strikes everyone around the wielder, but an unskilled wielder cuts themselves on a miss."),
    "pair":       ("Pair", "Fought two at once: the second blade parries while the first strikes."),
    "hidden":     ("Hidden", "Carried unseen: passes a town's weapon ban unless the bearer is searched."),
    "pikebreaker":("Pike-breaker", "Long enough to hew through spear shafts: double harm against spears and halberds."),
    "tool":       ("Tool", "Doubles as a tool: clears vines and brush, and cuts wood, at a woodcutter's speed."),
    "fist":       ("Fist", "Worn on the arm: it cannot be dropped or disarmed, and thrusts land with the whole arm's weight."),
    "glass":      ("Glass edge", "Edged with obsidian or teeth: harms players and monsters alike at half strength, and loses its edge after each fight until re-knapped."),
    "ceremony":   ("Ceremony", "A sword of office, not of battle: only a town's or kingdom's ruler, or its judge, may bear one; it marks their authority in the Chronicle."),
    "training":   ("Training", "Leaves no lasting wound: blows tire and bruise but never kill. Sparring with it trains a fighting skill at half the speed of real fighting, and safely."),
    "shield":     ("Shield partner", "Balanced for fighting behind a shield: striking from behind a raised shield is no slower."),
    "reach":      ("Reach", "Longer than its kind: strikes from a step further away."),
}

MAKES = ["unkindled", "rootkin", "firebrands", "tidefolk", "rimeborn", "skyborn", "duskbound", "rebuilt"]
LEARN = {
    "all": "Known to every smith",
    "people": "Taught by smiths of its people",
    "tomb": "Learned only from a pattern found in the tombs",
}

S = []


def sword(id, name, fam, origin, size, desc, variations, traits, make, land, learn, gen, aka="", mat=None, note=""):
    g = dict(gen)
    if mat:
        g["mat"] = mat
    g.setdefault("make", make)
    S.append(dict(id=id, name=name, aka=aka, fam=fam, origin=origin, size=size, desc=desc,
                  variations=variations, traits=traits, make=make, land=land, learn=learn,
                  note=note, gen=g))


def G(L, w, grip, prof="taper", tip="point", taper=0.85, edge="double", guard="cross", gw=0.09,
      pommel="wheel", fuller=0.0, th=0.0, cs=0.0, p=2.0, rc=0.0, prongs=None, wrap="leather", **more):
    d = dict(L=L, w=w, grip=grip, prof=prof, tip=tip, taper=taper, edge=edge, guard=guard, gw=gw,
             pommel=pommel, fuller=fuller, th=th, cs=cs, p=p, rc=rc, prongs=prongs or [], wrap=wrap)
    d.update(more)
    return d


# ------------------------------------------------------------------ ancient and Bronze Age
sword("khopesh", "Khopesh", "ancient", "Egypt and Canaan, about 2500 to 1300 BC",
      "About 50 to 60 cm, a third of it a straight shaft", "A bronze blade that runs straight from the hilt, then bends into a sickle with the edge on the outside of the curve. Hilt and blade are often one casting.",
      ["Early long-shafted Canaanite khopesh", "Later short-shafted Egyptian khopesh", "Ceremonial gilded khopesh of the pharaohs"],
      ["hook", "hew"], "duskbound", "Carried by the Duskbound; found in the dark biome's tombs", "tomb",
      G([0.36, 0.42], 0.022, [0.12, 0.14], prof="sickle", tip="round", taper=0.92, edge="single", guard="none", pommel="cap", th=1.6, cs=0.42, p=1.2), mat="bronze")
sword("harpe", "Harpe", "ancient", "Ancient Greece and Thrace",
      "About 45 to 60 cm", "A straight blade with a hooked spur standing back from its edge near the tip, like a sickle grafted onto a sword.",
      ["Straight-bladed harpe with a single back-hook", "Sickle-bladed harpe"],
      ["hook", "cut"], "duskbound", "The Duskbound's reaping blade", "tomb",
      G([0.45, 0.55], 0.02, [0.11, 0.13], prof="parallel", guard="langet", gw=0.04, pommel="ball", prongs=[[0.72, -1, 0.22, 150, 0.7]]))
sword("naue2", "Leaf sword (Naue II)", "ancient", "Bronze Age Europe, about 1300 to 800 BC",
      "About 55 to 75 cm", "A leaf-shaped bronze blade swelling past its middle, its flat tang flanged so that bone or wood plates could be riveted on as a grip, ending in a fishtail pommel.",
      ["Flange-hilted sword (Griffzungenschwert)", "Antenna-hilted sword", "Solid-hilted sword cast in one piece"],
      ["cut", "shield"], "rootkin", "Forged by the Rootkin in the old way, in bronze", "people",
      G([0.55, 0.72], 0.022, [0.09, 0.11], prof="leaf", guard="block", gw=0.035, pommel="fish", fuller=0.0), mat="bronze")
sword("xiphos", "Xiphos", "ancient", "Ancient Greece, about 800 to 300 BC",
      "About 45 to 60 cm", "A double-edged leaf-shaped blade with a short cross-guard; the sidearm of the hoplite behind his spear and shield.",
      ["Short Spartan xiphos", "Longer hoplite xiphos", "Iron and bronze versions"],
      ["thrust", "cut", "shield"], "skyborn", "The Skyborn's sidearm", "people",
      G([0.45, 0.6], 0.021, [0.1, 0.12], prof="leaf", guard="cross", gw=0.05, pommel="disc", fuller=0.3))
sword("kopis", "Kopis and makhaira", "ancient", "Ancient Greece and its neighbours",
      "About 50 to 65 cm", "A single-edged blade that curves forward and widens towards its tip, putting its weight into a downward chop; the grip often ends in a hook to keep the hand.",
      ["Kopis, the heavy forward-curved chopper", "Makhaira, the lighter, straighter cutter", "Thracian and Egyptian forms"],
      ["hew", "cut"], "rootkin", "The Rootkin's chopper", "people",
      G([0.5, 0.65], 0.022, [0.1, 0.12], prof="cleaver", tip="point", taper=0.85, edge="single", guard="none", pommel="bird", th=-0.45, cs=0.25, p=1.6))
sword("falcata", "Falcata", "ancient", "Iberia, 5th to 1st centuries BC",
      "About 45 to 55 cm", "A forward-curved single-edged blade, widening at the tip and growing double-edged near the point, with a hilt hooked over the knuckles and carved as a bird's or horse's head.",
      ["Horse-head hilt", "Bird-head hilt", "Inlaid falcatas with silver patterns"],
      ["hew", "cut"], "rootkin", "The Rootkin's war-chopper", "tomb",
      G([0.45, 0.55], 0.024, [0.09, 0.1], prof="cleaver", taper=0.82, edge="single", guard="knuckle", gw=0.03, pommel="bird", th=-0.5, cs=0.2, p=1.5))
sword("gladius", "Gladius", "ancient", "Rome, 3rd century BC to 3rd century AD",
      "About 45 to 68 cm", "A short double-edged legionary sword with a long point, a rounded wooden guard and a ball pommel, made for stabbing from behind a large shield.",
      ["Gladius Hispaniensis: longer, with a waisted, leaf-like blade", "Mainz pattern: tapering, with a long point", "Fulham pattern: straighter, with a shorter point", "Pompeii pattern: parallel edges, short point"],
      ["thrust", "shield"], "unkindled", "Every army's short sword", "all",
      G([0.45, 0.66], 0.025, [0.09, 0.1], prof="wasp", taper=0.8, guard="block", gw=0.045, pommel="ball"))
sword("spatha", "Spatha", "ancient", "Rome and the Germanic peoples, 1st to 7th centuries",
      "About 75 to 100 cm", "A long straight double-edged sword, first for Roman cavalry, then the sword of the Germanic peoples, ancestor of the Viking sword.",
      ["Roman cavalry spatha", "Late Roman infantry spatha", "Germanic ring-sword with a ring on the pommel"],
      ["cut", "mounted", "reach"], "rimeborn", "The Rimeborn's horseman's sword", "people",
      G([0.75, 0.95], 0.024, [0.1, 0.12], prof="parallel", taper=0.9, guard="block", gw=0.05, pommel="ball", fuller=0.6))
sword("sica", "Sica", "ancient", "Thrace, Dacia and Illyria",
      "About 40 to 45 cm", "A short curved blade with its edge on the inside of the curve, made to reach round a shield; Rome feared it as the assassin's blade.",
      ["Dagger-length sica", "Longer gladiators' sica"],
      ["hook", "hidden"], "duskbound", "The Duskbound's assassin's blade", "people",
      G([0.36, 0.45], 0.016, [0.09, 0.1], prof="taper", edge="single", guard="cross", gw=0.03, pommel="ball", th=-0.7, cs=0.3, p=1.5))
sword("falx", "Falx", "ancient", "Dacia, 1st and 2nd centuries",
      "About 80 cm of blade on a long grip", "A two-handed sickle-sword with its edge on the inside of the curve, able to reach over a shield and split helmets; Roman soldiers added armour to their arms because of it.",
      ["One-handed sica-like falx", "Two-handed war falx"],
      ["hook", "hew", "pikebreaker"], "duskbound", "The Duskbound's war-scythe", "tomb",
      G([0.75, 0.85], 0.022, [0.35, 0.45], prof="parallel", taper=0.9, edge="single", guard="none", pommel="cap", th=-1.0, cs=0.3, p=1.4))
sword("rhomphaia", "Rhomphaia", "ancient", "Thrace, 4th to 1st centuries BC",
      "Blade 60 to 80 cm on a grip almost as long", "A long, straight or gently curved single-edged blade on a long two-handed handle, a polearm and a sword at once.",
      ["Straight rhomphaia", "Slightly curved rhomphaia"],
      ["hew", "reach", "pikebreaker"], "duskbound", "Carried by Duskbound wardens", "tomb",
      G([0.6, 0.8], 0.02, [0.45, 0.55], prof="parallel", taper=0.88, edge="single", guard="none", pommel="spike", th=-0.15, cs=0.3))
sword("akinakes", "Akinakes", "ancient", "Scythia and Persia, 1st millennium BC",
      "About 35 to 45 cm", "A short double-edged sword with a heart-shaped or winged guard and a bar or antenna pommel, worn at the right thigh.",
      ["Scythian gold-hilted akinakes", "Persian guardsman's akinakes"],
      ["thrust", "mounted"], "unkindled", "Desert riders' short sword", "people",
      G([0.35, 0.45], 0.02, [0.1, 0.11], prof="taper", guard="winged", gw=0.045, pommel="lobed"))
sword("latene", "La Tène sword", "ancient", "The Celts, 5th to 1st centuries BC",
      "About 60 to 90 cm", "A long straight slashing sword with a rounded tip, its hilt sometimes cast as a little human figure with arms and legs.",
      ["Early pointed La Tène sword", "Late long, round-tipped slashing sword", "Anthropoid-hilted sword"],
      ["cut", "reach"], "rootkin", "The Rootkin's long war sword", "people",
      G([0.6, 0.85], 0.022, [0.1, 0.12], prof="parallel", tip="round", taper=0.93, guard="block", gw=0.04, pommel="ball"))
sword("bronzejian", "Bronze jian", "ancient", "China, Spring and Autumn and Warring States periods",
      "About 45 to 60 cm", "A short double-edged bronze sword with a raised spine, often cast with a diamond pattern on the blade; the Sword of Goujian still holds its edge after 2,500 years.",
      ["Sword of Goujian pattern with a diamond lattice", "Two-tone bronze jian with a hard edge and soft spine"],
      ["thrust", "cut"], "skyborn", "The Skyborn's oldest pattern", "tomb",
      G([0.45, 0.58], 0.021, [0.08, 0.09], prof="taper", guard="langet", gw=0.03, pommel="disc"), mat="bronze")
sword("chiljido", "Seven-branched sword", "ancient", "Baekje (Korea), 4th century, kept in Japan",
      "About 75 cm", "A straight blade with three branches rising from each side in turn, six points and the tip making seven; a gift between kings, never meant for battle.",
      ["The single known original, inscribed in gold"],
      ["ceremony"], "skyborn", "Forged only as a gift between rulers", "tomb",
      G([0.7, 0.75], 0.016, [0.1, 0.11], prof="parallel", taper=0.9, guard="none", pommel="cap",
        prongs=[[0.3, 1, 0.12, 30, 0.6], [0.45, -1, 0.12, 30, 0.6], [0.6, 1, 0.11, 30, 0.6], [0.72, -1, 0.1, 30, 0.6], [0.83, 1, 0.08, 30, 0.6], [0.91, -1, 0.07, 30, 0.6]]))

# ------------------------------------------------------------------ early medieval and Viking age
sword("migration", "Migration-era sword", "early", "Germanic Europe, 5th to 8th centuries",
      "About 75 to 80 cm", "A broad, straight, pattern-welded blade with a wide fuller, a short guard and a capped pommel; the sword of the Sutton Hoo king.",
      ["Ring-sword with a ring on the pommel, a sign of a lord's gift", "Pattern-welded blade", "Garnet-inlaid hilt"],
      ["cut", "shield"], "rimeborn", "The Rimeborn's chieftain's sword", "people",
      G([0.74, 0.8], 0.025, [0.09, 0.1], prof="parallel", tip="round", taper=0.92, guard="cross", gw=0.045, pommel="lobed", fuller=0.75))
sword("viking", "Viking sword", "early", "Scandinavia and beyond, 8th to 11th centuries",
      "About 75 to 90 cm", "A straight double-edged blade with a deep fuller, a short thick guard and a heavy lobed or tea-cosy pommel, balanced for cutting from behind a round shield.",
      ["Petersen's hilt types, from the early type H to the late type X", "Ulfberht blades, of near-pure crucible steel", "Five-lobed pommels", "Tea-cosy and brazil-nut pommels", "Pattern-welded blades"],
      ["cut", "shield"], "rimeborn", "The Rimeborn's own sword", "people",
      G([0.75, 0.9], 0.026, [0.09, 0.105], prof="parallel", taper=0.88, guard="cross", gw=0.05, pommel="lobed", fuller=0.8))
sword("seax", "Seax", "early", "The Saxons, Franks and Norse, 5th to 11th centuries",
      "From a 15 cm knife to a 75 cm langseax", "A single-edged blade with a thick back, often 'broken-backed' with the spine angling down sharply to the point; knife, tool and sword in one.",
      ["Short seax (a knife)", "Broken-back seax", "Langseax, sword-length", "Inlaid seaxes with runes on the blade"],
      ["cut", "tool"], "rimeborn", "Every Rimeborn carries one", "all",
      G([0.4, 0.7], 0.022, [0.1, 0.13], prof="parallel", tip="clip", taper=0.72, edge="single", guard="none", pommel="cap"))

# ------------------------------------------------------------------ knightly and late medieval
sword("arming", "Arming sword", "knightly", "Europe, 11th to 15th centuries",
      "About 70 to 80 cm", "The knight's one-handed sword: a straight double-edged blade, a cross-guard and a disc or wheel pommel, worn with a shield.",
      ["Oakeshott types X to XIV, from broad cutters to tapering thrusters", "Brazil-nut pommel", "Wheel pommel", "Scent-stopper pommel"],
      ["cut", "thrust", "shield"], "unkindled", "The common sword of every land", "all",
      G([0.7, 0.8], 0.024, [0.1, 0.12], prof="taper", taper=0.82, guard="cross", gw=0.1, pommel="wheel", fuller=0.6))
sword("longsword", "Longsword", "knightly", "Europe, 13th to 16th centuries",
      "About 85 to 110 cm, with a grip for two hands", "A straight double-edged sword with a long grip, used in both hands, or one; the heart of the German and Italian fencing schools, who gripped the blade itself to thrust through armour.",
      ["Hand-and-a-half or bastard sword", "Oakeshott types XV to XX", "Stiff, tapering armour-fighting longswords", "Broad cutting longswords"],
      ["cut", "thrust", "bind"], "unkindled", "Known to every smith", "all",
      G([0.88, 1.05], 0.024, [0.2, 0.26], prof="taper", taper=0.8, guard="cross", gw=0.12, pommel="scent", fuller=0.5))
sword("gretewar", "Great war sword", "knightly", "Europe, 13th and 14th centuries",
      "About 100 to 115 cm", "The 'grete war sword': a long heavy sword for both hands, ancestor of the true two-handers.",
      ["Early hand-and-a-half war swords", "Heavy two-handed war swords"],
      ["cut", "reach"], "unkindled", "Known to every smith", "all",
      G([1.0, 1.12], 0.026, [0.22, 0.27], prof="taper", taper=0.85, guard="cross", gw=0.14, pommel="wheel", fuller=0.6))
sword("estoc", "Estoc", "knightly", "Europe, 14th to 17th centuries",
      "About 90 to 130 cm", "An edgeless sword, a long stiff spike of square or diamond section, made only to thrust through the gaps of plate armour.",
      ["One-handed estoc for horsemen", "Two-handed estoc", "The English tuck"],
      ["thrust", "mounted", "reach"], "skyborn", "The Skyborn's armour-piercer", "people",
      G([0.9, 1.15], 0.012, [0.18, 0.24], prof="needle", taper=0.5, guard="cross", gw=0.1, pommel="scent"))
sword("falchion", "Falchion", "knightly", "Europe, 11th to 16th centuries",
      "About 70 to 80 cm", "A single-edged sword that widens towards its tip like a cleaver, on an ordinary cross-hilt; a cheap, brutal cutter.",
      ["Cleaver falchion (the Conyers falchion)", "Cusped falchion with a notched back (the Thorpe falchion)", "Messer-hilted falchion"],
      ["hew", "cut"], "unkindled", "The common soldier's cleaver", "all",
      G([0.68, 0.78], 0.026, [0.1, 0.11], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="cross", gw=0.09, pommel="wheel"))
sword("messer", "Messer", "knightly", "The German lands, 14th to 16th centuries",
      "From 50 cm to over 110 cm", "A single-edged sword built like a knife, its grip slabs riveted to a flat tang, with a little nail standing out from the guard to protect the hand.",
      ["Bauernwehr, the peasant's short messer", "Langes Messer, one-handed", "Grosses Messer", "Kriegsmesser, the two-handed war messer"],
      ["cut", "hew"], "unkindled", "The townsman's sword everywhere", "all",
      G([0.6, 0.85], 0.022, [0.12, 0.15], prof="parallel", tip="clip", taper=0.82, edge="single", guard="messer", gw=0.08, pommel="cap", th=0.12, cs=0.5))
sword("zweihander", "Zweihänder", "knightly", "The Holy Roman Empire, 16th century",
      "Up to 180 cm in all", "A huge two-handed sword with an unsharpened ricasso below the guard, parrying hooks at its top, and a long grip; carried by the Landsknechts who were paid double to fight in the front rank against pikes.",
      ["Bidenhänder", "Flame-bladed zweihänder", "Processional and parade swords, too heavy to fight with"],
      ["pikebreaker", "bind", "reach"], "firebrands", "The Firebrands' front-rank sword", "people",
      G([1.15, 1.3], 0.028, [0.3, 0.38], prof="parallel", taper=0.9, guard="cross", gw=0.17, pommel="scent", rc=0.16, fuller=0.3,
        prongs=[[0.16, 1, 0.05, 90, 0.5], [0.16, -1, 0.05, 90, 0.5]]))
sword("flamberge", "Flamberge", "knightly", "Europe, 16th and 17th centuries",
      "Up to 170 cm in all", "A two-handed sword whose blade waves like a flame along its length, said to make its wounds harder to heal and to jar an enemy's blade.",
      ["Flame-bladed two-hander (Flammenschwert)", "Flame-bladed rapier"],
      ["wave", "pikebreaker", "bind"], "firebrands", "The Firebrands' fire-blade", "tomb",
      G([1.1, 1.25], 0.028, [0.3, 0.36], prof="flame", taper=0.9, guard="cross", gw=0.16, pommel="scent", rc=0.15,
        prongs=[[0.15, 1, 0.05, 90, 0.5], [0.15, -1, 0.05, 90, 0.5]]))
sword("claymore", "Claidheamh mòr (Highland claymore)", "knightly", "Scotland, 15th to 17th centuries",
      "About 140 cm in all", "A Highland two-hander whose quillons slope forward towards the blade and end in quatrefoils.",
      ["Highland claymore with quatrefoil quillons", "Clamshell-hilted claymore", "Lowland two-hander"],
      ["cut", "reach", "pikebreaker"], "rimeborn", "The Rimeborn's highland sword", "people",
      G([1.0, 1.1], 0.026, [0.27, 0.33], prof="parallel", taper=0.88, guard="quatrefoil", gw=0.15, pommel="wheel", fuller=0.4))
sword("executioner", "Executioner's sword", "knightly", "Europe, 16th to 18th centuries",
      "About 80 to 90 cm", "A broad, heavy, two-handed blade with no point, its end cut square or rounded, often engraved with mottoes of justice and mercy.",
      ["Square-ended German executioner's sword", "Round-ended sword of justice", "Engraved and pierced blades"],
      ["ceremony", "hew"], "duskbound", "Borne only by a town's judge", "people",
      G([0.8, 0.9], 0.03, [0.22, 0.26], prof="parallel", tip="square", taper=0.99, guard="cross", gw=0.1, pommel="disc"))
sword("cinquedea", "Cinquedea", "knightly", "Northern Italy, 15th and 16th centuries",
      "About 35 to 55 cm", "A short civilian sword, 'five fingers' wide at the hilt and tapering fast to a point, its blade stepped with several fullers and often etched.",
      ["Dagger-length cinquedea", "Sword-length cinquedea", "Etched and gilt blades"],
      ["thrust", "cut"], "skyborn", "A Skyborn city-dweller's sword", "people",
      G([0.35, 0.52], 0.045, [0.1, 0.11], prof="widebase", taper=0.3, guard="drooped", gw=0.06, pommel="cap", fuller=0.45))
sword("schiavona", "Schiavona", "knightly", "Venice and Dalmatia, 16th to 18th centuries",
      "About 85 cm", "A broadsword with a close basket hilt and a cat's-head pommel, carried by the Doge's Dalmatian guard.",
      ["Early cage-hilted schiavona", "Late full-basket schiavona"],
      ["guarded", "cut"], "tidefolk", "The Tidefolk's harbour-guard sword", "people",
      G([0.82, 0.9], 0.023, [0.1, 0.11], prof="parallel", taper=0.88, guard="basket", gw=0.06, pommel="cat", fuller=0.4))
sword("katzbalger", "Katzbalger", "knightly", "The German Landsknechts, 16th century",
      "About 70 cm", "A short, broad arming sword with a figure-of-eight guard, made for brawling in the press of battle.",
      ["Early S-guard katzbalger", "Figure-of-eight katzbalger"],
      ["cut", "hew"], "firebrands", "The Firebrands' brawling sword", "people",
      G([0.62, 0.7], 0.028, [0.1, 0.11], prof="parallel", tip="round", taper=0.9, guard="figure8", gw=0.06, pommel="fish"))
sword("dussack", "Dussack", "knightly", "Bohemia and the German lands, 16th century",
      "About 60 to 80 cm", "A curved single-edged sword, often made in one piece with a hole cut in the blade's end for the hand; used by soldiers and in the fencing schools.",
      ["Steel war dussack", "One-piece dussack with a cut-out grip", "Leather or wooden training dussack"],
      ["cut", "hew"], "unkindled", "Known to every smith", "all",
      G([0.6, 0.75], 0.022, [0.1, 0.11], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="knuckle", gw=0.05, pommel="cap", th=0.3, cs=0.2))
sword("state", "Sword of state", "knightly", "Royal courts across Europe",
      "Often over 120 cm", "A great sword carried point-up before a monarch as a sign of royal power, rich with gilding and jewels.",
      ["Coronation swords", "Swords of mercy with blunted tips (Curtana)", "Bearing swords carried in procession"],
      ["ceremony"], "unkindled", "Forged only for a kingdom", "tomb",
      G([1.0, 1.15], 0.028, [0.25, 0.3], prof="parallel", taper=0.9, guard="cross", gw=0.16, pommel="scent", fuller=0.6))

# ------------------------------------------------------------------ Renaissance and early modern
sword("sidesword", "Side-sword", "renaissance", "Italy and Spain, 16th century",
      "About 80 to 90 cm", "The bridge between the knightly sword and the rapier: a cut-and-thrust blade with a hilt grown side rings and a knuckle bow.",
      ["Spada da lato with side rings", "Espada ropera, the 'dress sword' worn with civilian clothes"],
      ["cut", "thrust", "guarded"], "skyborn", "The Skyborn duellist's first sword", "people",
      G([0.8, 0.9], 0.019, [0.1, 0.12], prof="taper", taper=0.78, guard="swept", gw=0.1, pommel="scent", fuller=0.3))
sword("rapier", "Rapier", "renaissance", "Europe, 16th and 17th centuries",
      "About 100 to 115 cm", "A long, narrow thrusting sword with an elaborate hilt of bars and rings, or a cup, fought in duels with a parrying dagger in the other hand.",
      ["Swept-hilt rapier", "Cup-hilt rapier", "Pappenheimer rapier with pierced shells", "Flame-bladed rapier"],
      ["thrust", "guarded", "reach"], "skyborn", "The Skyborn duellist's blade", "people",
      G([1.0, 1.12], 0.013, [0.1, 0.11], prof="needle", taper=0.45, guard="swept", gw=0.12, pommel="scent"))
sword("cuprapier", "Cup-hilt rapier", "renaissance", "Spain and Italy, 17th century",
      "About 105 to 115 cm", "A long rapier whose hand is covered by a deep steel cup, with long straight quillons and a knuckle bow.",
      ["Spanish taza", "Italian cup hilt"],
      ["thrust", "guarded", "reach"], "skyborn", "The Skyborn master's blade", "tomb",
      G([1.05, 1.12], 0.012, [0.1, 0.11], prof="needle", taper=0.45, guard="cup", gw=0.14, pommel="ball"))
sword("smallsword", "Small sword", "renaissance", "Europe, late 17th and 18th centuries",
      "About 75 to 85 cm", "A light court sword with a three-sided blade made only to thrust, a small shell guard and a knuckle bow; the gentleman's sword.",
      ["Colichemarde, wide near the hilt and needle-thin beyond", "Court sword", "Mourning swords in black steel"],
      ["thrust", "hidden"], "skyborn", "The Skyborn courtier's sword", "people",
      G([0.75, 0.82], 0.011, [0.09, 0.1], prof="needle", taper=0.4, guard="shell", gw=0.05, pommel="ball"))
sword("walloon", "Walloon sword", "renaissance", "The Low Countries and Scandinavia, 17th century",
      "About 85 cm", "A cavalry and infantry sword with a pierced double shell, a thumb ring and a knuckle bow.",
      ["Swedish and Dutch patterns", "The heavy cavalry 'pallasch'"],
      ["cut", "thrust", "guarded"], "unkindled", "Known to every smith", "all",
      G([0.82, 0.9], 0.02, [0.1, 0.11], prof="taper", taper=0.82, guard="shell", gw=0.07, pommel="ball", fuller=0.4))
sword("mortuary", "Mortuary sword", "renaissance", "England, 17th century",
      "About 85 cm", "A broad cut-and-thrust sword with a dish-like basket, named after the faces chiselled on its hilt, said to mourn the executed King Charles I.",
      ["Mortuary hilt with chiselled faces", "Plain dish-hilt broadsword"],
      ["guarded", "cut"], "duskbound", "The Duskbound's mourning sword", "people",
      G([0.82, 0.9], 0.022, [0.1, 0.11], prof="parallel", taper=0.88, guard="basket", gw=0.065, pommel="ball", fuller=0.4))
sword("broadsword", "Basket-hilted broadsword", "renaissance", "Scotland and England, 17th and 18th centuries",
      "About 80 to 85 cm", "A straight double-edged blade inside a full steel basket that encloses the whole hand; in Scotland, now often called the claymore.",
      ["Scottish basket-hilted broadsword", "English basket hilt", "Backsword version with one edge"],
      ["guarded", "cut"], "rimeborn", "The Rimeborn's clansman's sword", "people",
      G([0.8, 0.85], 0.022, [0.09, 0.1], prof="parallel", taper=0.88, guard="basket", gw=0.065, pommel="ball", fuller=0.35))
sword("backsword", "Backsword", "renaissance", "Europe, 16th to 18th centuries",
      "About 80 to 90 cm", "A straight sword with one edge and a thick back, often basket-hilted; a soldier's sword.",
      ["Basket-hilted backsword", "Cavalry backsword", "Mortuary backsword"],
      ["cut", "guarded"], "unkindled", "Known to every smith", "all",
      G([0.8, 0.9], 0.021, [0.1, 0.11], prof="parallel", tip="clip", taper=0.85, edge="single", guard="knuckle", gw=0.08, pommel="ball", fuller=0.5))
sword("spadroon", "Spadroon", "renaissance", "Europe, 18th century",
      "About 75 to 85 cm", "A light straight sword for both cut and thrust, between the small sword and the sabre.",
      ["Officers' spadroons", "Naval spadroons"],
      ["thrust", "cut"], "skyborn", "The Skyborn officer's sword", "people",
      G([0.75, 0.82], 0.014, [0.1, 0.11], prof="taper", tip="spear", taper=0.75, edge="single", guard="knuckle", gw=0.06, pommel="ball", fuller=0.6))
sword("hanger", "Hanger", "renaissance", "Europe, 17th and 18th centuries",
      "About 50 to 65 cm", "A short, slightly curved single-edged sword worn by hunters, sailors and foot soldiers.",
      ["Hunting hanger with a stag-horn grip", "Infantry hanger", "Naval hanger"],
      ["cut", "tool"], "tidefolk", "Every sailor's sidearm", "all",
      G([0.5, 0.65], 0.017, [0.09, 0.1], prof="parallel", tip="clip", taper=0.8, edge="single", guard="shell", gw=0.04, pommel="cap", th=0.15, cs=0.4))
sword("cutlass", "Cutlass", "renaissance", "Seafaring nations, 17th to 19th centuries",
      "About 60 to 75 cm", "A short, heavy, slightly curved sailor's sword with a broad blade for cutting through rigging and boarders, its hand covered by a sheet-steel bowl.",
      ["The British 1804 naval cutlass with a bowl guard", "The figure-of-eight guard cutlass", "The 1860 American naval cutlass", "Pirates' cutlasses, often shortened sabres"],
      ["cut", "guarded", "tool"], "tidefolk", "The Tidefolk's own sword", "people",
      G([0.6, 0.72], 0.022, [0.1, 0.12], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="bowl", gw=0.06, pommel="cap", th=0.22, cs=0.2))

# ------------------------------------------------------------------ sabres
sword("sabre", "Cavalry sabre", "sabres", "Europe, 17th to 20th centuries",
      "About 80 to 90 cm", "A curved, single-edged cavalry sword with a knuckle bow, made to cut from the saddle at a gallop.",
      ["The British 1796 light cavalry sabre, deeply curved", "The 1796 heavy cavalry sword, straight with a hatchet tip", "The infantry briquet", "The French 1822 light cavalry sabre"],
      ["mounted", "cut", "draw"], "unkindled", "Every rider's sword", "all",
      G([0.8, 0.88], 0.017, [0.1, 0.12], prof="parallel", tip="clip", taper=0.85, edge="single", guard="knuckle", gw=0.07, pommel="cap", fuller=0.7, th=0.35, cs=0.1, p=1.3))
sword("hussar", "Hussar sabre", "sabres", "Hungary and Poland, 16th to 18th centuries",
      "About 80 to 90 cm", "A deeply curved sabre with a widened point, the sword of the Hungarian hussars and the winged Polish hussars.",
      ["Hungarian hussar sabre", "Polish szabla with a closed hilt", "Karabela with an eagle's-head pommel", "Armenian-style Polish sabre"],
      ["mounted", "cut", "draw"], "skyborn", "The winged Skyborn riders' sword", "people",
      G([0.8, 0.88], 0.017, [0.1, 0.11], prof="yelman", taper=0.85, edge="single", guard="cross", gw=0.05, pommel="bird", th=0.45, cs=0.15, p=1.3))
sword("mameluke", "Mameluke sword", "sabres", "Egypt's Mamluks, then the officers of Britain and America",
      "About 80 cm", "A curved sabre with a simple cross-guard and a grip of ivory or bone, adopted by the Marines after the Barbary war.",
      ["Original Mamluk shamshir-style blades", "The United States Marine Corps officer's sword"],
      ["mounted", "cut", "ceremony"], "unkindled", "An officer's sword of honour", "people",
      G([0.78, 0.85], 0.016, [0.1, 0.11], prof="parallel", taper=0.85, edge="single", guard="cross", gw=0.05, pommel="pistol", wrap="bone", th=0.45, cs=0.15, p=1.4))
sword("shashka", "Shashka", "sabres", "The Caucasus and the Cossacks, 18th to 20th centuries",
      "About 80 to 90 cm", "A slightly curved single-edged sword with no guard at all and a split, beak-like pommel, carried edge-up and drawn in a single stroke.",
      ["Circassian shashka", "Cossack shashka", "Gurda-bladed shashka", "Dragoon shashka with a knuckle guard"],
      ["draw", "mounted", "cut"], "rimeborn", "The Rimeborn riders' sword", "people",
      G([0.8, 0.88], 0.016, [0.12, 0.14], prof="parallel", tip="clip", taper=0.88, edge="single", guard="none", pommel="bird", fuller=0.6, th=0.2, cs=0.2))
sword("kilij", "Kilij", "sabres", "The Turks and the Ottoman Empire, 15th to 19th centuries",
      "About 75 to 85 cm", "A strongly curved sabre whose last third widens into the yelman, a flared, back-edged tip that gives terrible cutting power.",
      ["Pala, shorter and wider", "Turko-Mongol sabre, its ancestor", "Persian-bladed kilij"],
      ["cut", "mounted", "hew"], "unkindled", "The desert riders' sabre", "people",
      G([0.75, 0.84], 0.018, [0.1, 0.11], prof="yelman", taper=0.88, edge="single", guard="cross", gw=0.06, pommel="pistol", th=0.6, cs=0.2, p=1.4))
sword("yatagan", "Yatagan", "sabres", "The Ottoman Empire, 16th to 19th centuries",
      "About 60 to 80 cm", "A forward-curved single-edged sword with no guard and a hilt that flares into two 'ears' that rest against the hand.",
      ["Balkan yatagans with silver hilts", "Anatolian yatagans with bone 'ears'"],
      ["cut", "hew"], "unkindled", "The desert foot soldier's sword", "people",
      G([0.6, 0.75], 0.018, [0.11, 0.13], prof="parallel", taper=0.85, edge="single", guard="none", pommel="ears", wrap="bone", th=-0.45, cs=0.35, p=1.6))

# ------------------------------------------------------------------ Middle East and North Africa
sword("shamshir", "Shamshir", "mideast", "Persia, from the 16th century",
      "About 75 to 90 cm", "A slender, deeply curved sabre with no yelman, its curve so strong that it is useless to thrust, made for a drawing cut from horseback; the 'scimitar' of the West.",
      ["Persian 'lion's tail' shamshir", "Mughal shamshir", "Watered-steel (wootz) blades"],
      ["cut", "mounted", "draw"], "unkindled", "The desert's own sword", "people",
      G([0.75, 0.9], 0.015, [0.1, 0.11], prof="parallel", taper=0.85, edge="single", guard="cross", gw=0.05, pommel="pistol", th=0.95, cs=0.15, p=1.3))
sword("saif", "Saif", "mideast", "Arabia",
      "About 75 to 90 cm", "The Arabian sword, straight or gently curved, with a simple cross-guard; the word itself means sword.",
      ["Straight early Arab saif", "Curved later saif", "Omani and Hadhrami forms"],
      ["cut", "mounted"], "unkindled", "The desert's straight sword", "all",
      G([0.75, 0.88], 0.019, [0.1, 0.12], prof="parallel", taper=0.85, guard="cross", gw=0.06, pommel="pistol", th=0.25, cs=0.3))
sword("nimcha", "Nimcha", "mideast", "Morocco and North Africa, 18th and 19th centuries",
      "About 75 to 90 cm", "A curved, single-edged sword with forward-bent quillons, a knuckle bow and an angled pommel, carried by Barbary corsairs.",
      ["Moroccan nimcha", "Omani nimcha", "Corsairs' nimchas with European blades"],
      ["cut", "guarded"], "tidefolk", "The Tidefolk corsairs' sword", "people",
      G([0.75, 0.85], 0.018, [0.1, 0.11], prof="parallel", taper=0.85, edge="single", guard="knuckle", gw=0.06, pommel="pistol", th=0.3, cs=0.25))
sword("flyssa", "Flyssa", "mideast", "The Kabyle of Algeria",
      "About 50 to 100 cm", "A long, very slender single-edged sword tapering to a needle point, its hilt ending in a carved animal's head.",
      ["Short flyssa", "Long flyssa", "Engraved brass-inlaid blades"],
      ["thrust", "reach"], "unkindled", "Desert hill-folk's sword", "people",
      G([0.6, 0.95], 0.016, [0.11, 0.13], prof="needle", taper=0.4, edge="single", guard="none", pommel="bird"))
sword("takouba", "Takouba", "mideast", "The Tuareg of the Sahara",
      "About 75 to 90 cm", "A long, straight, double-edged sword with a cross-hilt and a round pommel, worn by Tuareg men as a mark of standing.",
      ["Takouba with European trade blades", "Locally forged takouba"],
      ["cut", "mounted"], "unkindled", "The desert caravans' sword", "people",
      G([0.75, 0.88], 0.02, [0.1, 0.11], prof="parallel", tip="round", taper=0.9, guard="cross", gw=0.05, pommel="disc", fuller=0.6))
sword("kaskara", "Kaskara", "mideast", "Sudan, Chad and Eritrea",
      "About 90 cm", "A long, straight, double-edged sword with a cross-hilt, carried in a scabbard widened at the tip.",
      ["Mahdist kaskara", "Engraved Sudanese kaskara"],
      ["cut", "reach"], "unkindled", "The southern desert's sword", "people",
      G([0.85, 0.95], 0.02, [0.1, 0.11], prof="parallel", tip="spear", taper=0.85, guard="cross", gw=0.07, pommel="disc", fuller=0.7))
sword("shotel", "Shotel", "mideast", "Ethiopia",
      "About 100 cm along its curve", "A double-edged blade curved into almost a half circle, used to reach round a shield and strike at the back of the bearer, or to pull a rider down.",
      ["Ethiopian shotel", "Ceremonial shotel"],
      ["hook"], "duskbound", "The Duskbound's shield-reaper", "tomb",
      G([0.8, 0.95], 0.017, [0.1, 0.11], prof="taper", taper=0.85, guard="none", pommel="cap", th=2.6, cs=0.05, p=1.0))
sword("pulwar", "Pulwar", "mideast", "Afghanistan",
      "About 75 to 85 cm", "A curved sword with quillons bent towards the blade and a disc pommel, often with a broad, flaring tip.",
      ["Pulwar with a yelman-like tip", "Pulwar with a plain tip"],
      ["cut", "mounted"], "unkindled", "The desert's mountain sword", "people",
      G([0.75, 0.85], 0.017, [0.09, 0.1], prof="yelman", taper=0.88, edge="single", guard="recurved", gw=0.05, pommel="disc", th=0.5, cs=0.2))
sword("forked", "Forked-tip sword", "mideast", "Ottoman, Persian and Indian smiths, 17th to 19th centuries",
      "About 80 to 90 cm", "A sword whose tip splits into two points, after the revered forked sword of Islamic tradition, as shown on Ottoman banners; forged copies are rare and treasured.",
      ["Ottoman forked blade", "Indian forked blade"],
      ["cut", "bind"], "unkindled", "Treasured and rare", "tomb",
      G([0.8, 0.88], 0.022, [0.1, 0.11], prof="parallel", tip="fork", taper=0.84, guard="cross", gw=0.06, pommel="pistol", fuller=0.5))

# ------------------------------------------------------------------ Africa south of the Sahara
sword("ida", "Ida", "africa", "The Yoruba of West Africa",
      "About 50 to 70 cm", "A heavy, leaf-shaped double-edged sword, the weapon of the Yoruba warrior.",
      ["War ida", "Ceremonial ida of the Ogun cult"],
      ["hew", "cut"], "rootkin", "The Rootkin's leaf blade", "people",
      G([0.5, 0.68], 0.028, [0.1, 0.12], prof="leaf", guard="none", pommel="ball"))
sword("ngulu", "Ngulu (executioner's sword)", "africa", "The Ngombe and Poto of the Congo",
      "About 60 cm", "A broad blade curving and widening into a sickle-like head, often pierced; once used in executions, later carried as a mark of rank.",
      ["Ngombe ngulu", "Poto and Doko forms"],
      ["ceremony", "hew"], "duskbound", "The Duskbound judge's blade", "tomb",
      G([0.55, 0.62], 0.03, [0.12, 0.14], prof="cleaver", tip="round", taper=0.88, guard="none", pommel="ball", th=0.9, cs=0.45, p=1.2))
sword("seme", "Seme", "africa", "The Maasai of East Africa",
      "About 45 to 60 cm", "A leaf-shaped double-edged short sword, narrow at the hilt and broad near the tip, carried in a red leather sheath.",
      ["Maasai seme", "Kikuyu and Kalenjin forms"],
      ["cut", "tool"], "rootkin", "The Rootkin herders' sword", "people",
      G([0.45, 0.6], 0.016, [0.1, 0.11], prof="leaf", taper=0.8, guard="none", pommel="cap"))

# ------------------------------------------------------------------ South Asia
sword("talwar", "Talwar", "southasia", "India, 16th to 19th centuries",
      "About 75 to 85 cm", "A curved sword with a disc pommel and a short cross-guard, often with a knuckle bow; the sword of the Rajputs, Mughals and Sikhs.",
      ["Rajput talwar", "Sikh tulwar", "Talwar with a knuckle guard", "Tegha, the broad heavy talwar", "Wootz-bladed talwar"],
      ["cut", "mounted"], "unkindled", "The desert's hilt-disc sword", "people",
      G([0.75, 0.85], 0.019, [0.08, 0.09], prof="parallel", taper=0.85, edge="single", guard="knuckle", gw=0.05, pommel="mushroom", th=0.45, cs=0.2))
sword("khanda", "Khanda", "southasia", "India, from ancient times",
      "About 80 to 100 cm", "A straight, broad, double-edged sword widening to a blunt tip, with a basket hilt and a spike rising from the pommel to guard the arm.",
      ["Rajput khanda", "Maratha khanda", "Khanda with a stiffened, reinforced blade"],
      ["hew", "guarded"], "firebrands", "The Firebrands' broad sword", "people",
      G([0.8, 0.95], 0.025, [0.09, 0.1], prof="spatulate", tip="round", taper=0.92, guard="basket", gw=0.06, pommel="spike"))
sword("firangi", "Firangi", "southasia", "The Marathas of India, 17th and 18th centuries",
      "About 90 to 100 cm", "A long straight sword with a European blade set in an Indian basket hilt; its name means 'foreigner'.",
      ["Firangi with a German blade", "Firangi with a locally forged blade"],
      ["thrust", "guarded", "reach"], "unkindled", "Known to every smith", "people",
      G([0.9, 1.0], 0.019, [0.09, 0.1], prof="taper", taper=0.82, guard="basket", gw=0.06, pommel="spike", fuller=0.6))
sword("pata", "Pata (gauntlet sword)", "southasia", "The Marathas of India",
      "Blade about 100 cm, gauntlet about 30 cm", "A long straight blade fixed to a steel gauntlet that covers the hand and forearm; the hand grips a bar inside.",
      ["War pata", "Pata with a tiger or elephant's-head gauntlet"],
      ["fist", "reach", "thrust"], "rebuilt", "The rebuilt's arm-blade", "tomb",
      G([0.9, 1.0], 0.02, [0.1, 0.11], prof="taper", taper=0.85, guard="gauntlet", gw=0.05, pommel="none", fuller=0.6))
sword("urumi", "Urumi", "southasia", "Kerala, India",
      "Blades up to 1.5 m or more", "A whip of flexible steel bands on one handle, swung in sweeping circles; one of the hardest weapons on Earth to learn.",
      ["Single-blade urumi", "Many-bladed urumi with four or more bands"],
      ["flex"], "tidefolk", "The Tidefolk's whip-sword", "tomb",
      G([1.3, 1.6], 0.01, [0.12, 0.13], prof="parallel", taper=0.95, guard="cross", gw=0.04, pommel="ball", flex=True))
sword("aruval", "Aruval", "southasia", "Tamil Nadu and Kerala",
      "About 50 to 70 cm", "A heavy machete-sword with a forward-angled head, a farmer's tool and a weapon of temple guardians.",
      ["Farm aruval", "Temple guardian's long aruval"],
      ["tool", "hew"], "rootkin", "The Rootkin's field blade", "all",
      G([0.5, 0.65], 0.022, [0.12, 0.15], prof="cleaver", tip="square", taper=0.97, edge="single", guard="none", pommel="cap", th=-0.6, cs=0.6, p=1.2))
sword("kora", "Kora", "southasia", "Nepal",
      "About 60 cm", "A forward-curved single-edged sword that widens into a broad, rounded head, used in battle and in sacrifice.",
      ["War kora", "Ceremonial kora with an engraved eye on the blade"],
      ["hew"], "rootkin", "The Rootkin's mountain sword", "people",
      G([0.55, 0.65], 0.02, [0.1, 0.11], prof="cleaver", tip="round", taper=0.88, edge="single", guard="disc", gw=0.03, pommel="disc", th=-0.6, cs=0.3, p=1.3))
sword("khukuri", "Khukuri", "southasia", "Nepal",
      "About 25 to 45 cm", "A heavy, inward-curved knife-sword, as much a tool as a weapon, with a notch (the cho) at its base.",
      ["Service khukuri", "Bhojpure khukuri", "Long ceremonial khukuri"],
      ["tool", "hew"], "rootkin", "Every Rootkin carries one", "all",
      G([0.26, 0.4], 0.024, [0.11, 0.12], prof="cleaver", taper=0.85, edge="single", guard="block", gw=0.02, pommel="cap", th=-0.55, cs=0.25, p=1.4))
sword("kastane", "Kastane", "southasia", "Sri Lanka, 17th and 18th centuries",
      "About 60 to 70 cm", "A short, single-edged, slightly curved sword whose hilt is carved as a lion-like beast's head, with quillons ending in dragon heads; a mark of rank given by kings.",
      ["Silver-hilted court kastane", "Plainer soldiers' kastane"],
      ["cut", "ceremony"], "tidefolk", "The Tidefolk islanders' sword of rank", "tomb",
      G([0.55, 0.68], 0.016, [0.1, 0.11], prof="parallel", taper=0.88, edge="single", guard="knuckle", gw=0.05, pommel="bird", th=0.25, cs=0.2))
sword("ayudhakatti", "Ayudha katti", "southasia", "Kerala, India",
      "About 40 to 60 cm", "A heavy single-edged blade, broad and forward-curved, held in one hand; a tool for clearing land and a weapon of the Coorg people.",
      ["Kerala ayudha katti", "Coorg ayudha katti, worn at the back of the belt"],
      ["hew", "tool"], "rootkin", "The Rootkin's clearing blade", "people",
      G([0.4, 0.55], 0.025, [0.1, 0.12], prof="cleaver", tip="square", taper=0.97, edge="single", guard="none", pommel="cap", th=-0.3, cs=0.4))
sword("sosunpattah", "Sosun pattah", "southasia", "India",
      "About 65 to 75 cm", "A forward-curved, leaf-shaped single-edged sword, like a yatagan, its name meaning 'lily leaf'.",
      ["Sosun pattah with a talwar hilt", "Sosun pattah with a basket hilt"],
      ["hew", "cut"], "unkindled", "The desert's lily-leaf sword", "tomb",
      G([0.65, 0.75], 0.02, [0.08, 0.09], prof="leaf", edge="single", guard="cross", gw=0.04, pommel="mushroom", th=-0.4, cs=0.3))

# ------------------------------------------------------------------ China
sword("jian", "Jian", "china", "China, from the 7th century BC",
      "About 45 to 80 cm", "A straight double-edged sword with a slim, tapering blade and a small guard, called 'the gentleman of weapons'; fought with precision and footwork.",
      ["Han jian of iron", "Tang jian", "Ming and Qing jian", "The light 'tai chi' jian", "Two-handed changjian"],
      ["thrust", "cut"], "skyborn", "The Skyborn's own sword", "people",
      G([0.6, 0.8], 0.017, [0.11, 0.14], prof="taper", taper=0.85, guard="langet", gw=0.04, pommel="disc", wrap="cord"))
sword("dao", "Dao", "china", "China",
      "About 70 to 90 cm", "The single-edged sabre of China, 'the general of weapons', with a disc guard and a slight curve.",
      ["Liuyedao, the willow-leaf sabre", "Bagua dao, an oversized training sabre", "Yanmaodao, the goose-quill sabre, straight until the tip", "Niuweidao, the oxtail sabre, widening at the tip", "Peidao, the waist sabre"],
      ["cut", "mounted"], "unkindled", "Known to every smith", "all",
      G([0.7, 0.85], 0.018, [0.11, 0.14], prof="parallel", tip="clip", taper=0.85, edge="single", guard="disc", gw=0.035, pommel="cap", wrap="cord", th=0.25, cs=0.3))
sword("zhanmadao", "Zhanmadao", "china", "China, Song dynasty",
      "Over 2 m in all", "The 'horse-chopping sabre': a long two-handed single-edged blade on a long grip, made to cut down cavalry.",
      ["Song zhanmadao", "Later horse-cutting blades"],
      ["pikebreaker", "hew", "reach"], "firebrands", "The Firebrands' horse-cutter", "tomb",
      G([1.05, 1.2], 0.022, [0.45, 0.6], prof="parallel", tip="clip", taper=0.88, edge="single", guard="disc", gw=0.04, pommel="cap", wrap="cord"))
sword("miaodao", "Miao dao", "china", "China, Ming and Qing dynasties",
      "About 120 cm in all", "A long, narrow, two-handed sabre with a long grip and a gentle curve.",
      ["Changdao", "Wodao", "Republican-era miao dao"],
      ["cut", "reach"], "unkindled", "Known to every smith", "people",
      G([0.85, 0.95], 0.015, [0.3, 0.36], prof="parallel", taper=0.88, edge="single", guard="disc", gw=0.035, pommel="cap", wrap="cord", th=0.2, cs=0.3))
sword("dadao", "Dadao", "china", "China, late 19th and 20th centuries",
      "About 60 to 100 cm", "A broad, heavy, cleaver-like single-edged blade on a long grip, wielded in two hands.",
      ["Short dadao", "Long two-handed dadao"],
      ["hew", "tool"], "firebrands", "The Firebrands' great cleaver", "people",
      G([0.6, 0.85], 0.03, [0.22, 0.28], prof="cleaver", tip="clip", taper=0.9, edge="single", guard="disc", gw=0.035, pommel="ring", wrap="cord"))
sword("hookswords", "Hook swords", "china", "Northern China",
      "About 90 cm", "Paired swords with a hook at the tip, a crescent blade guarding the hand and a spike for a pommel; the hooks lock together to make one long weapon.",
      ["Tiger-head hook swords", "Double hooks (shuang gou)"],
      ["hook", "pair", "bind"], "duskbound", "The Duskbound's hooked pair", "tomb",
      G([0.7, 0.8], 0.012, [0.12, 0.13], prof="parallel", taper=0.99, tip="round", guard="crescent", gw=0.07, pommel="spike", th=3.0, cs=0.82, p=1.0))
sword("butterfly", "Butterfly swords", "china", "Southern China",
      "About 30 to 40 cm", "A pair of short, broad single-edged blades with a D-guard and a small hook, carried in one scabbard and fought together.",
      ["Wing Chun butterfly swords", "Southern boatmen's butterfly swords"],
      ["pair", "cut", "hidden"], "tidefolk", "The Tidefolk's paired blades", "people",
      G([0.3, 0.4], 0.024, [0.1, 0.11], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="knuckle", gw=0.035, pommel="cap"))

# ------------------------------------------------------------------ Japan
sword("tsurugi", "Tsurugi", "japan", "Japan, before the 10th century",
      "About 60 to 90 cm", "An ancient straight, double-edged sword, older than the curved blades of the samurai.",
      ["Bronze tsurugi", "Iron tsurugi", "Sacred swords kept in shrines"],
      ["thrust", "cut"], "skyborn", "A Skyborn shrine sword", "tomb",
      G([0.6, 0.85], 0.018, [0.12, 0.15], prof="taper", taper=0.85, guard="disc", gw=0.03, pommel="ring"))
sword("chokuto", "Chokutō", "japan", "Japan, before the 10th century",
      "About 60 to 90 cm", "A straight, single-edged sword, the ancestor of the curved tachi.",
      ["Kiriha-zukuri chokutō", "Hira-zukuri chokutō"],
      ["cut", "thrust"], "skyborn", "The Skyborn's old straight blade", "people",
      G([0.6, 0.85], 0.016, [0.14, 0.16], prof="parallel", tip="clip", taper=0.88, edge="single", guard="disc", gw=0.03, pommel="ring"))
sword("tachi", "Tachi", "japan", "Japan, 10th to 16th centuries",
      "About 70 to 80 cm of blade", "A long, deeply curved sword worn hanging edge-down from the belt, made for cutting from horseback.",
      ["Kodachi, the short tachi", "Ōdachi, the great tachi"],
      ["mounted", "cut"], "skyborn", "The Skyborn riders' curved sword", "people",
      G([0.7, 0.8], 0.015, [0.22, 0.26], prof="parallel", taper=0.92, edge="single", guard="disc", gw=0.04, pommel="cap", wrap="ito", th=0.3, cs=0.05, p=1.0))
sword("katana", "Katana", "japan", "Japan, from the 15th century",
      "About 60 to 73 cm of blade", "A curved, single-edged sword worn edge-up through the sash, drawn and cut in one motion; its edge hardened, its spine soft, the line between them showing as a wave (the hamon).",
      ["Uchigatana", "Shinogi-zukuri blades", "Blades with a straight, wavy or clove-pattern hamon"],
      ["draw", "cut"], "skyborn", "The Skyborn's own curved sword", "people",
      G([0.62, 0.73], 0.015, [0.24, 0.28], prof="parallel", taper=0.93, edge="single", guard="disc", gw=0.04, pommel="cap", wrap="ito", th=0.2, cs=0.05, p=1.0))
sword("wakizashi", "Wakizashi", "japan", "Japan, from the 15th century",
      "About 30 to 60 cm of blade", "The short companion of the katana; the pair is the daishō, worn by the samurai alone. It went everywhere, even indoors.",
      ["Ō-wakizashi, long", "Ko-wakizashi, short"],
      ["draw", "pair", "hidden"], "duskbound", "Worn always, even indoors", "people",
      G([0.35, 0.55], 0.014, [0.14, 0.16], prof="parallel", taper=0.92, edge="single", guard="disc", gw=0.032, pommel="cap", wrap="ito", th=0.15, cs=0.05, p=1.0))
sword("odachi", "Ōdachi (nodachi)", "japan", "Japan, 14th and 15th centuries",
      "Blades of 90 cm to well over 1 m", "A huge field sword carried on the back, used against cavalry and as a banner of a warrior's might.",
      ["Nodachi, the 'field sword'", "Shrine offerings too large to wield"],
      ["pikebreaker", "reach", "cut"], "firebrands", "The Firebrands' great curved sword", "people",
      G([0.95, 1.15], 0.017, [0.32, 0.4], prof="parallel", taper=0.93, edge="single", guard="disc", gw=0.045, pommel="cap", wrap="ito", th=0.3, cs=0.05, p=1.0))
sword("nagamaki", "Nagamaki", "japan", "Japan, 12th to 14th centuries",
      "Blade about 60 to 90 cm, handle as long", "A long sword-blade on a handle as long as the blade, between a sword and a halberd.",
      ["Nagamaki-naoshi, cut down to sword length"],
      ["reach", "hew", "pikebreaker"], "firebrands", "The Firebrands' long-handled blade", "tomb",
      G([0.6, 0.85], 0.017, [0.6, 0.8], prof="parallel", taper=0.92, edge="single", guard="disc", gw=0.04, pommel="cap", wrap="ito", th=0.25, cs=0.05, p=1.0))
sword("ninjato", "Ninjatō", "japan", "Japanese legend and 20th-century film",
      "About 50 to 60 cm of blade", "A short, straight sword with a square guard, as popular stories show the ninja's sword; no historical example survives.",
      ["The popular square-guarded form"],
      ["hidden", "draw"], "duskbound", "A Duskbound shadow's blade", "people",
      G([0.5, 0.6], 0.015, [0.2, 0.24], prof="parallel", tip="clip", taper=0.9, edge="single", guard="square", gw=0.04, pommel="cap", wrap="ito"),
      note="Shown as legend, not history.")
sword("shikomizue", "Sword cane (shikomizue)", "japan", "Japan, and in Europe as the sword stick",
      "About 50 to 80 cm", "A blade hidden inside a walking stick or staff, its hilt looking like the stick's handle.",
      ["Japanese shikomizue", "European sword stick", "Swords hidden in canes, umbrellas and flutes"],
      ["hidden", "thrust", "draw"], "duskbound", "The Duskbound's hidden blade", "tomb",
      G([0.5, 0.8], 0.012, [0.16, 0.2], prof="parallel", taper=0.88, edge="single", guard="none", pommel="cap", wrap="wood"))

# ------------------------------------------------------------------ Korea
sword("hwandudaedo", "Ring-pommel sword (hwandudaedo)", "korea", "Korea, Three Kingdoms period",
      "About 70 to 90 cm", "A straight single-edged sword whose pommel is a ring, often holding the figure of a dragon or phoenix.",
      ["Plain ring pommel", "Dragon or phoenix ring pommel", "Triple-ring pommel"],
      ["cut", "ceremony"], "skyborn", "A Skyborn lord's sword", "people",
      G([0.7, 0.85], 0.017, [0.12, 0.14], prof="parallel", tip="clip", taper=0.9, edge="single", guard="none", pommel="ring"))
sword("hwando", "Hwando", "korea", "Korea, Joseon dynasty",
      "About 65 to 80 cm", "A curved single-edged sword with a disc guard, the Joseon army's sword.",
      ["Military hwando", "Officer's hwando", "Ssangsudo, the two-handed long hwando"],
      ["cut", "draw"], "unkindled", "Known to every smith", "people",
      G([0.65, 0.8], 0.015, [0.14, 0.18], prof="parallel", taper=0.9, edge="single", guard="disc", gw=0.035, pommel="cap", wrap="cord", th=0.18, cs=0.1))
sword("saingeom", "Four-tiger sword (saingeom)", "korea", "Korea, Joseon dynasty",
      "About 70 cm", "A straight double-edged sword forged only at the hour, day, month and year of the tiger, inscribed with stars, to drive away evil.",
      ["Four-tiger sword (saingeom)", "Three-tiger sword (samingeom)"],
      ["ceremony"], "skyborn", "Forged only on the realm's own days of power", "tomb",
      G([0.65, 0.75], 0.017, [0.12, 0.14], prof="taper", taper=0.85, guard="disc", gw=0.03, pommel="ring"),
      note="In the realm, forged only when the hour, day and month all fall on its metal's day.")

# ------------------------------------------------------------------ Southeast Asia and the Pacific
sword("dha", "Dha", "sea", "Burma, Thailand and their neighbours",
      "About 50 to 90 cm", "A slightly curved single-edged sword with a long grip and no guard, its blade often widening slightly to a squared or clipped tip.",
      ["Burmese dha", "Thai daab", "Laotian and Shan forms"],
      ["cut", "tool"], "rootkin", "The Rootkin's jungle sword", "people",
      G([0.55, 0.85], 0.017, [0.22, 0.3], prof="parallel", tip="clip", taper=0.88, edge="single", guard="none", pommel="cap", wrap="cord", th=0.18, cs=0.3))
sword("krabi", "Krabi", "sea", "Thailand",
      "About 60 to 75 cm", "A slightly curved single-edged sword used in Thai sword fighting (krabi-krabong).",
      ["Fighting krabi", "Ceremonial krabi"],
      ["cut", "pair"], "rootkin", "The Rootkin's fighting sword", "people",
      G([0.6, 0.72], 0.016, [0.13, 0.16], prof="parallel", taper=0.88, edge="single", guard="cross", gw=0.03, pommel="cap", th=0.2, cs=0.3))
sword("kris", "Kris (keris)", "sea", "Java and the Malay world",
      "From a 30 cm dagger to the 70 cm sword-kris of the Moro", "An asymmetric blade, straight or waved in an odd number of curves (luk), its steel patterned (pamor); in Java also an heirloom and a spiritual object.",
      ["Straight kris", "Waved kris of 3 to 13 luk", "Kalis (sundang), the long Moro sword-kris"],
      ["wave", "thrust"], "tidefolk", "The Tidefolk's heirloom blade", "people",
      G([0.45, 0.7], 0.022, [0.1, 0.11], prof="taper", taper=0.85, guard="block", gw=0.035, pommel="bird", snake=[0.6, 7]))
sword("kampilan", "Kampilan", "sea", "The southern Philippines",
      "About 90 to 100 cm", "A long single-edged sword widening towards a tip cut with a spike on its back, its hilt ending in a forked, open-mouthed pommel.",
      ["Maguindanao kampilan", "Iranun kampilan"],
      ["hew", "reach"], "tidefolk", "The Tidefolk raiders' sword", "tomb",
      G([0.88, 1.0], 0.02, [0.18, 0.22], prof="cleaver", tip="square", taper=0.98, edge="single", guard="cross", gw=0.04, pommel="fish",
        prongs=[[0.985, 1, 0.05, 40, 0.5]]))
sword("barong", "Barong", "sea", "The southern Philippines",
      "About 30 to 55 cm", "A thick, leaf-shaped single-edged blade that cleaves deep, with a cockatoo-head pommel.",
      ["Tausug barong", "Silver-mounted barong", "Pinuti, a longer, straighter Visayan cousin"],
      ["hew", "cut"], "tidefolk", "The Tidefolk boarders' blade", "people",
      G([0.35, 0.55], 0.028, [0.12, 0.14], prof="leaf", edge="single", guard="none", pommel="bird"))
sword("panabas", "Panabas", "sea", "The southern Philippines",
      "About 60 to 100 cm", "A forward-curved chopping sword with a long handle, widening to a broad head.",
      ["Battle panabas", "Executioner's panabas"],
      ["hew", "tool"], "tidefolk", "The Tidefolk's heavy chopper", "people",
      G([0.6, 0.8], 0.026, [0.3, 0.4], prof="cleaver", tip="square", taper=0.97, edge="single", guard="none", pommel="cap", th=-0.5, cs=0.5, p=1.4))
sword("bolo", "Bolo", "sea", "The Philippines",
      "About 30 to 50 cm", "A large farm knife that bulges towards the tip, the Filipino farmer's tool and, in revolt, his weapon.",
      ["Farm bolo", "Battle bolo (binangon)"],
      ["tool", "hew"], "rootkin", "Every Rootkin farmer's tool", "all",
      G([0.3, 0.5], 0.024, [0.12, 0.14], prof="leaf", tip="round", taper=0.88, edge="single", guard="none", pommel="cap"))
sword("mandau", "Mandau", "sea", "The Dayak of Borneo",
      "About 50 to 60 cm", "A single-edged blade, concave on one face and convex on the other, its hilt of carved horn decorated with hair.",
      ["War mandau with a carved antler hilt", "Working mandau"],
      ["cut", "tool"], "rootkin", "The Rootkin headhunters' blade", "people",
      G([0.5, 0.6], 0.02, [0.12, 0.13], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="none", pommel="bird", wrap="bone", th=0.15, cs=0.3))
sword("parang", "Parang and golok", "sea", "Malaysia and Indonesia",
      "About 25 to 50 cm", "Heavy jungle blades for clearing the way; the parang curves gently, the golok is shorter and thicker.",
      ["Parang", "Golok", "Klewang, a longer fighting version with a widened tip"],
      ["tool", "hew"], "rootkin", "Every Rootkin's jungle tool", "all",
      G([0.3, 0.5], 0.022, [0.11, 0.13], prof="cleaver", tip="clip", taper=0.85, edge="single", guard="none", pommel="cap", th=0.2, cs=0.4))
sword("leiomano", "Leiomano", "sea", "Hawai'i",
      "About 30 to 60 cm", "A flat wooden club-blade edged with rows of shark teeth, used to slash and tear.",
      ["Short hand leiomano", "Longer leiomano with a cord loop"],
      ["glass"], "tidefolk", "The Tidefolk's tooth-blade", "people",
      G([0.3, 0.55], 0.03, [0.12, 0.14], prof="paddle", tip="round", taper=0.85, guard="none", pommel="ring", wrap="cord", teeth="teeth"), mat="wood")

# ------------------------------------------------------------------ the Americas
sword("macuahuitl", "Macuahuitl", "americas", "The Mexica (Aztecs) and their neighbours",
      "About 70 to 120 cm", "A flat wooden sword-club with blades of razor-sharp obsidian set into both edges; Spanish witnesses wrote that it could cut off a horse's head.",
      ["One-handed macuahuitl", "Two-handed macuahuitl", "Mācuāhuitzōctli, a shorter club"],
      ["glass", "hew"], "firebrands", "The Firebrands' obsidian blade", "people",
      G([0.7, 0.95], 0.04, [0.18, 0.25], prof="paddle", tip="round", taper=0.9, guard="none", pommel="cap", wrap="cord", teeth="obsidian"), mat="wood",
      note="Obsidian comes from the demonic lands, around the Cinder Throat.")
sword("machete", "Machete", "americas", "Latin America and the Caribbean",
      "About 45 to 60 cm", "A broad, thin blade for cutting cane and clearing jungle; a tool first, a weapon when needed.",
      ["Cane machete", "Bolo machete", "Collins machete"],
      ["tool", "cut"], "rootkin", "Every jungle-dweller's tool", "all",
      G([0.45, 0.6], 0.022, [0.12, 0.13], prof="cleaver", tip="round", taper=0.88, edge="single", guard="none", pommel="cap"))

# ------------------------------------------------------------------ training
sword("waster", "Waster and federschwert", "training", "Europe",
      "As the sword it copies", "A wooden waster, or a blunt steel federschwert with a flared ricasso and a rounded tip, for practising the longsword.",
      ["Wooden waster", "Federschwert", "Training sabre and messer"],
      ["training"], "unkindled", "Every fencing hall", "all",
      G([0.9, 1.0], 0.016, [0.22, 0.26], prof="parallel", tip="round", taper=0.95, guard="cross", gw=0.11, pommel="scent", rc=0.12), mat="blunt")
sword("bokken", "Bokken and shinai", "training", "Japan",
      "As the katana", "A wooden katana (bokken), or a sword of four bamboo slats bound together (shinai), for safe practice.",
      ["Bokken", "Shinai", "Suburitō, a heavy practice bokken"],
      ["training"], "skyborn", "Every Skyborn practice hall", "all",
      G([0.62, 0.72], 0.016, [0.24, 0.28], prof="parallel", tip="round", taper=0.93, edge="single", guard="disc", gw=0.035, pommel="cap", th=0.15, cs=0.05, p=1.0), mat="wood")
sword("fencing", "Foil, épée and sporting sabre", "training", "Modern Europe",
      "About 88 cm of blade", "The light blunted swords of sport fencing, each with its own target and rules.",
      ["Foil", "Épée", "Sporting sabre"],
      ["training"], "skyborn", "The Skyborn fencing halls", "all",
      G([0.85, 0.9], 0.007, [0.1, 0.11], prof="needle", tip="round", taper=0.6, guard="cup", gw=0.06, pommel="ball"), mat="blunt")


def to_markdown():
    """The Codex's Swords tab, made from the list above."""
    fam_title = {f[0]: (f[1], f[2]) for f in FAMILIES}
    out = []
    A = out.append
    A("# The Swords of the Realm")
    A("Every sword pattern known on Earth can be forged in the realm, %d patterns in %d families, each with its variations. They keep their Earth names: in the realm's lore, the Forgotten knew every one, and their patterns survive in the tombs and in the hands of each people's smiths. The Sword Forge generator builds every pattern listed here." % (len(S), len(FAMILIES)))
    A("## How swords work in the realm")
    A("**What a sword harms.** The Codex's law holds for every sword: iron kills players, silver kills monsters, each harming the other at a quarter of its strength, and a silvered blade harms both at 70%. A pattern is a shape; the smith chooses its metal. Four materials break the pattern:")
    A("| Material | Swords | What it harms |\n| --- | --- | --- |\n"
      "| Bronze | The khopesh, the leaf sword, the bronze jian | As iron, at 85% of its strength, but it never rusts. Bronze is copper with tin, so bronze blades come from the old ways and the Rootkin's smiths |\n"
      "| Obsidian or teeth | The macuahuitl, the leiomano | Players and monsters alike at half strength; the edge dulls after each fight until re-knapped at a mason's bench. Obsidian is gathered in the demonic lands around the Cinder Throat; shark teeth come from the sea |\n"
      "| Wood | The bokken, the waster | Only bruises: a training blade (below) |\n"
      "| Blunt steel | The federschwert, the foil, the épée | Only bruises: a training blade |")
    A("**Kinds and numbers.** Every pattern falls into one of the Items tab's weapon kinds for its harm, speed and wear: a blade under 45 cm fights as a dagger; a one-handed blade as a sword, or as a sabre if curved and single-edged; a blade gripped in two hands as a great sword. Its traits then add to that.")
    A("**Traits.** Each pattern has one to three traits that change how it fights:")
    rows = "\n".join("| %s | %s |" % (v[0], v[1]) for v in TRAITS.values())
    A("| Trait | What it does |\n| --- | --- |\n" + rows)
    A("**Learning a pattern.** A smith can forge only the patterns they know. There are three ways to learn one:")
    A("| How | Which patterns |\n| --- | --- |\n"
      "| Known to every smith | The common swords of every land: the arming sword, the longsword, the messer, the dao, the sabre, the seax and the working blades |\n"
      "| Taught by its people | A people's own swords are taught by a smith of that people, in person, over three real days at their forge; or learned from a pattern-book written by such a smith, at half the speed |\n"
      "| Found in the tombs | Rare patterns survive only as pattern-scrolls or as blades in the tombs of the Forgotten. Studying a found blade at the forge for seven real days teaches its pattern; the blade is not harmed |")
    A("**Each people's make.** Every pattern belongs to a people's tradition, which gives it its colours and fittings when made by them. A smith of another people may forge it once they know it.")
    A("**Masterworks.** A master smith's blade of any pattern is sharper, lighter and wears slower, and is named in the tongue of the smith's people. Every blade bears its maker's mark.")
    A("**Shards and runes.** Any metal sword may take one shard and one rune at the enchanting table (see Runes).")
    learn = {"all": "Every smith", "people": "Its people", "tomb": "Tombs"}
    make_names = {"unkindled": "Unkindled", "rootkin": "Rootkin", "firebrands": "Firebrands", "tidefolk": "Tidefolk",
                  "rimeborn": "Rimeborn", "skyborn": "Skyborn", "duskbound": "Duskbound", "rebuilt": "the Rebuilt"}
    for fid, ftitle, fintro in FAMILIES:
        items = [s for s in S if s["fam"] == fid]
        if not items:
            continue
        A("## " + ftitle)
        A(fintro)
        lines = ["| Sword | From | Size and shape | Variations | Traits | In the realm |", "| --- | --- | --- | --- | --- | --- |"]
        for s in items:
            name = "**%s**" % s["name"] + (" (%s)" % s["aka"] if s["aka"] else "")
            shape = "%s. %s" % (s["size"], s["desc"])
            if s.get("note"):
                shape += " " + s["note"]
            var = " · ".join(s["variations"])
            tr = ", ".join(TRAITS[t][0] for t in s["traits"])
            realm = "%s. Make: %s. Learned from: %s" % (s["land"], make_names[s["make"]], learn[s["learn"]].lower())
            lines.append("| %s | %s | %s | %s | %s | %s |" % (name, s["origin"], shape.replace("|", "/"), var, tr, realm))
        A("\n".join(lines))
    return "\n\n".join(out)


if __name__ == "__main__":
    with open(os.path.join(HERE, "swords.json"), "w") as f:
        json.dump({"families": [{"id": a, "title": b} for a, b, _ in FAMILIES],
                   "traits": {k: {"name": v[0], "text": v[1]} for k, v in TRAITS.items()},
                   "swords": S}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "swords_codex.md"), "w") as f:
        f.write(to_markdown())
    by = {}
    for s in S:
        by[s["fam"]] = by.get(s["fam"], 0) + 1
    print(len(S), "patterns", by)

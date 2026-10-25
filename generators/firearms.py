#!/usr/bin/env python3
## The Veritas - the firearms of Earth's history, as the realm knows them.
##
## One list holds every firearm: where it comes from, what it is, its variations, its class (which sets
## its numbers under the Codex's laws), how it is fired and fed, the tier of workshop it needs, any
## traits, which people make it, and how a gunsmith learns it. Run it to write firearms_codex.md, the
## Codex's Firearms tab.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILIES = [
    ("early", "Fire lances and hand cannons", "The first guns: a tube, a charge of powder and a hole for the fire. Slow, wild and terrifying."),
    ("match", "Matchlocks", "A smouldering cord lowered into the pan by a trigger: the first gun aimed with both hands on the stock."),
    ("wheel", "Wheellocks", "A wound spring spins a steel wheel against stone: the first gun that needed no fire carried to it. Clockwork, and dear."),
    ("flint", "Snaphances, miquelets and flintlocks", "Flint struck against steel: for two centuries the gun of every army on Earth."),
    ("percussion", "Percussion guns and early breechloaders", "A cap of fulminate struck by a hammer, and the first guns loaded from the back."),
    ("cartridge", "Cartridge revolvers, single-shots and lever guns", "The metal cartridge: powder, ball and primer in one copper case, loaded in a moment."),
    ("bolt", "Bolt-action rifles", "A sliding bolt that opens, feeds and locks: the rifle of the great wars."),
    ("shotgun", "Shotguns", "Guns that throw a cloud of small shot: for birds, for the hunt and for the close fight."),
    ("pistol", "Self-loading pistols", "Pistols that reload themselves with the force of each shot, from a magazine in the grip."),
    ("machine", "Machine guns", "Guns that fire as long as the trigger is held and the belt lasts, from the hand crank to the electric motor."),
    ("auto", "Self-loading and automatic rifles, and submachine guns", "Shoulder guns that fire by themselves: self-loaders, submachine guns and the assault rifle."),
    ("long", "Long-range and anti-armour rifles", "Rifles for the far shot, and the heavy rifles made to pierce armour plate."),
    ("air", "Air, spring and steam guns", "Guns with no powder at all: compressed air, a wound spring or steam. The Steam tradition's quiet weapons."),
    ("rocket", "Rockets, grenades and launchers", "Fire that flies by itself, and the tubes that throw bursting charges."),
    ("artillery", "Cannon and artillery", "Guns too heavy to carry: cast at the foundry, drawn by horses or engines, set on walls and ships."),
    ("odd", "Strange and singular guns", "The oddities of gunsmithing: guns hidden in canes, blades with barrels, guns that fire many ways at once."),
]

# Each class: harm (a plain iron sword = 10), shots before reloading, time to reload, rate, effective range, weight,
# recoil, wear points, how far its shot is heard. Numbers are starting values, tuned once people are playing.
CLASSES = {
    "handcannon": ("Hand cannon", "20", "1", "45 s", "One shot", "20 m", "5 kg", "Braced", "200", "300 m"),
    "smoothlong": ("Smoothbore long gun", "24", "1", "20 s", "One shot", "50 m (80 at most)", "5 kg", "Heavy", "500", "300 m"),
    "riflemuzzle": ("Rifled muzzle-loader", "26", "1", "40 s", "One shot", "200 m", "4.5 kg", "Heavy", "500", "300 m"),
    "pistol1": ("Single-shot pistol", "18", "1", "25 s", "One shot", "30 m", "1.5 kg", "Light", "400", "200 m"),
    "scatter": ("Scattergun", "30 close, falling fast", "1 or 2", "20 s muzzle, 6 s breech", "One shot", "15 m", "4 kg", "Heavy", "500", "250 m"),
    "breech1": ("Breech-loading single-shot", "26", "1", "4 s", "One shot", "250 m", "4.5 kg", "Heavy", "600", "350 m"),
    "revolver": ("Revolver", "16", "5 or 6", "8 s (60 s for a cap-and-ball cylinder)", "As fast as the trigger", "40 m", "1.4 kg", "Light", "600", "250 m"),
    "lever": ("Lever-action repeater", "20", "7 to 15", "1 s a round", "1 a second", "150 m", "4 kg", "Medium", "650", "300 m"),
    "boltrifle": ("Bolt-action rifle", "26", "5", "3 s with a clip", "1 every 1.5 s", "200 m (400 with a scope)", "4 kg", "Heavy", "700", "400 m"),
    "pump": ("Repeating shotgun", "30 close", "5", "1 s a shell", "1 a second", "20 m", "3.6 kg", "Heavy", "650", "250 m"),
    "selfpistol": ("Self-loading pistol", "14", "8 to 17", "2 s", "As fast as the trigger", "40 m", "1 kg", "Light", "700", "250 m"),
    "selfrifle": ("Self-loading rifle", "26", "8 to 20", "2 s", "As fast as the trigger", "250 m", "4.4 kg", "Heavy", "800", "400 m"),
    "smg": ("Submachine gun", "11 a shot", "20 to 71", "3 s", "10 a second", "60 m", "4 kg", "Light", "900", "250 m"),
    "assault": ("Assault rifle", "18 a shot", "20 to 30", "3 s", "10 a second", "300 m", "3.5 kg", "Medium", "1,000", "350 m"),
    "lmg": ("Light machine gun", "20 a shot", "30 to 100", "6 s", "10 a second", "600 m", "10 kg", "Braced (a bipod)", "1,200", "500 m"),
    "hmg": ("Heavy machine gun", "26 a shot", "A belt of 250", "10 s", "10 a second", "1,000 m", "25 kg and a mount", "Mounted", "2,000", "800 m"),
    "crank": ("Rapid-firing gun", "12 a shot", "A hopper or belt", "10 s", "8 a second, cranked", "100 m", "15 kg and a mount", "Mounted", "1,500", "500 m"),
    "longrifle": ("Long-range rifle", "32", "1 to 10", "4 s", "1 every 2 s", "800 m", "6 kg", "Braced", "800", "500 m"),
    "antiarmour": ("Anti-armour rifle", "60 against vehicles and plate", "1 to 5", "5 s", "1 every 3 s", "500 m", "16 kg", "Braced", "500", "600 m"),
    "airgun": ("Air or steam gun", "18", "20 a tank", "A minute to pump a tank", "1 a second", "120 m", "5 kg", "Light", "600", "20 m"),
    "rocket": ("Rocket or launcher", "80, bursting over 3 m", "1", "10 s", "One shot", "150 m", "7 kg", "Braced", "Each rocket used up; the tube 100", "1 km"),
    "artillery": ("Cannon", "Breaks walls (see The strength of walls)", "1", "A minute with a crew", "One shot", "1 km", "From 200 kg to many tonnes", "Mounted", "2,000", "3 km"),
}

IGNITIONS = {
    "touch": ("Touch-hole", "A burning match or coal held to a hole by hand: one hand free to aim at most. Misfires 1 time in 5, and every time in rain"),
    "match": ("Matchlock", "A smouldering cord lowered by a trigger. The cord must be kept lit (it glows at night and gives the shooter away), burns out in rain, and misfires 1 time in 4"),
    "wheel": ("Wheellock", "A spring wound with a spanner spins a steel wheel against pyrite. Can be carried loaded and fired at once; misfires 1 time in 10; the clockwork needs a clockmaker"),
    "flint": ("Flintlock", "Flint strikes steel over the pan. Misfires 1 time in 6, 1 time in 3 in rain; the flint wears out after 30 shots"),
    "cap": ("Percussion cap", "A hammer strikes a cap of fulminate (made from quicksilver at an alchemist's still). Misfires 1 time in 50, and works in rain"),
    "cartridge": ("Cartridge", "The primer is in the copper case itself. Misfires 1 time in 200; works in rain and underwater for a moment"),
    "electric": ("Electric", "An electric spark or motor fires the gun. Needs a battery or a line; never fails while powered"),
    "none": ("No powder", "Air, a spring, steam or rocket fuel; see the class"),
}

TIERS = {
    1: ("Hand-forged", "A forge and anvil, a gunsmith's bench and a powder bench. Barrels are forged and welded by hand", "Gunsmithing 0"),
    2: ("Workshop", "Adds a boring machine driven by a water wheel, steam or a motor, for true and rifled barrels, and a clockmaker's bench for springs and locks", "Gunsmithing 25"),
    3: ("Machined", "Adds an engineer's bench and steel; presses that draw copper cases; clearpowder from the refinery. Parts must fit to a hair, so they are machined, not filed", "Gunsmithing 50"),
    4: ("Factory", "Adds powered machines that make matching parts by the hundred (automatic forge, presses, a turning shop); springs and actions for guns that fire by themselves. One gunsmith can still make one by hand, at ten times the time", "Gunsmithing 75"),
    5: ("Foundry", "Cannon are cast at the foundry in bronze or iron, then bored at a great boring machine; a crew and a team of beasts or an engine move them", "Smithing 50 and gunsmithing 50"),
}

TRAITS = {
    "rifled": ("Rifled", "Spiral grooves spin the shot: it flies true to the class's full range. Smoothbores scatter beyond half of it"),
    "smooth": ("Smoothbore", "No rifling: quick to load, wild at range, and it can fire shot as well as ball"),
    "breech": ("Breech-loading", "Loaded from the back: can be reloaded lying down or behind cover"),
    "repeater": ("Repeater", "Holds several rounds and is worked by hand between shots"),
    "selfload": ("Self-loading", "The force of each shot readies the next"),
    "auto": ("Automatic", "Fires while the trigger is held. A long burst climbs off the target and heats the barrel fast"),
    "mounted": ("Mounted", "Must stand on a tripod, a carriage, a wall, a vehicle or a ship to be fired"),
    "braced": ("Braced", "Fired free-hand, it throws the shooter back and the shot goes wild; from a rest or a bipod it is steady"),
    "scatter": ("Scatter", "Throws many small shot: hard to miss up close, weak far off; can fire a single slug instead"),
    "silent": ("Quiet", "Heard only to about 20 m; no flash and no smoke"),
    "hidden": ("Hidden", "Small enough to carry unseen; passes a town's weapon ban unless the bearer is searched"),
    "volley": ("Volley", "Several barrels fired at once or one after another"),
    "double": ("Double", "Two barrels: two shots before reloading"),
    "bayonet": ("Bayonet", "Takes a bayonet: in close, it fights as a short spear (harm 11, reach 2 m)"),
    "scope": ("Scope", "Carries a lens sight of Sun glass: sees 4 to 10 times nearer; a glint gives the shooter away in sunlight"),
    "cooled": ("Cooled", "A water or air jacket: it can fire long bursts before the barrel overheats"),
    "crank": ("Cranked", "Fired by turning a crank, not by the powder's force: it never jams from a misfire"),
    "blade": ("Blade and gun", "A blade and a gun in one: fights as a dagger or sword when empty"),
    "wallbreaker": ("Wall-breaker", "Harms walls, gates and vehicles as a siege engine does"),
    "burst": ("Bursting", "Its shot bursts on striking, harming everything within a few metres"),
    "beast": ("Elephant gun", "Built to stop the greatest beasts and the Lords: harm doubled against monsters larger than a horse (silver shot still needed)"),
    "ceremony": ("Ceremony", "A gun of rank, gilded or inlaid: worth twice its metal, and marks its bearer as a leader to all who see it"),
    "fragile": ("Fragile", "Easily fouled or jammed by sand, mud and frost; must be cleaned after every fight"),
    "flare": ("Signal", "Fires flares and signal shells as well as shot"),
}

MAKES = {"unkindled": "Unkindled", "rootkin": "Rootkin", "firebrands": "Firebrands", "tidefolk": "Tidefolk", "rimeborn": "Rimeborn",
         "skyborn": "Skyborn", "duskbound": "Duskbound", "rebuilt": "Rebuilt"}
LEARN = {"all": "every gunsmith", "people": "its people", "tomb": "tombs", "invent": "invention or a saved design"}

F = []


def gun(name, fam, origin, desc, variations, cls, ign, tier, make, land, learn, traits=()):
    F.append(dict(name=name, fam=fam, origin=origin, desc=desc, variations=variations, cls=cls, ign=ign, tier=tier,
                  make=make, land=land, learn=learn, traits=list(traits)))


# ---------------------------------------------------------------- fire lances and hand cannons
gun("Fire lance", "early", "China, 10th to 13th centuries", "A bamboo or paper tube of powder tied to a spear, spitting flame and shards a few metres. The ancestor of every gun.", ["Bamboo fire lance", "Iron-barrelled fire lance", "Fire lance with porcelain shards"], "handcannon", "touch", 1, "skyborn", "The Skyborn's oldest fire-weapon", "tomb", ["smooth", "blade"])
gun("Heilongjiang hand cannon", "early", "China, about 1288", "The oldest dated gun: a short bronze tube with a bulging chamber, fixed to a wooden pole.", ["Xanadu gun", "Bronze hand cannon on a pole"], "handcannon", "touch", 1, "skyborn", "Found in the oldest Skyborn tombs", "tomb", ["smooth"])
gun("Handgonne", "early", "Europe, 14th and 15th centuries", "An iron or bronze tube on a wooden tiller, braced under the arm or against the ground and fired with a hot wire or a match.", ["Tannenberg handgonne", "Loshult gun", "Hook gun (Hakenbüchse), hooked over a wall"], "handcannon", "touch", 1, "unkindled", "Known to every gunsmith", "all", ["smooth", "braced"])
gun("Píšťala", "early", "Bohemia, the Hussite wars, 15th century", "The Hussites' hand gun, fired from behind wagon forts; its name, 'pipe', gave the world the word pistol.", ["Hand píšťala", "Heavy wagon píšťala"], "handcannon", "touch", 1, "unkindled", "Known to every gunsmith", "all", ["smooth"])
gun("Chongtong", "early", "Korea, 14th to 16th centuries", "Korean bronze hand cannons, some firing several arrows or balls at once.", ["Seungja chongtong", "Sechongtong, a tiny hand gun"], "handcannon", "touch", 1, "skyborn", "The Skyborn's arrow-gun", "people", ["smooth"])

# ---------------------------------------------------------------- matchlocks
gun("Arquebus", "match", "Europe, 15th and 16th centuries", "The first true shoulder gun: a matchlock with a curved stock held against the cheek.", ["Hackbut", "Caliver, a standard-bore arquebus", "Petronel, braced against the chest"], "smoothlong", "match", 1, "unkindled", "Known to every gunsmith", "all", ["smooth"])
gun("Spanish musket", "match", "Spain and Europe, 16th and 17th centuries", "A heavy matchlock fired from a forked rest, its ball able to pierce plate armour.", ["Rest musket", "Lighter Dutch musket"], "smoothlong", "match", 1, "unkindled", "Known to every gunsmith", "all", ["smooth", "braced"])
gun("Tanegashima", "match", "Japan, from 1543", "Japan's matchlock, copied from Portuguese guns at Tanegashima island and made by the hundred thousand.", ["Teppō", "Ōzutsu, a hand cannon fired from the hip", "Bajō-zutsu, a horseman's matchlock"], "smoothlong", "match", 1, "skyborn", "The Skyborn's matchlock", "people", ["smooth"])
gun("Tüfek", "match", "The Ottoman Empire", "The Janissaries' long matchlock, later a flintlock, often richly inlaid.", ["Janissary tüfek", "Inlaid tüfek"], "smoothlong", "match", 1, "firebrands", "The Firebrands' long gun", "people", ["smooth"])
gun("Toradar", "match", "India", "The Indian matchlock: a long, slender barrel and a thin straight stock, often painted and inlaid.", ["Rajput toradar", "Maratha toradar", "Gilded toradar"], "smoothlong", "match", 1, "unkindled", "The desert's matchlock", "people", ["smooth", "ceremony"])
gun("Niaochong and jochong", "match", "China and Korea", "The 'bird gun', the matchlock of the Ming and of Joseon Korea.", ["Ming niaochong", "Korean jochong"], "smoothlong", "match", 1, "skyborn", "The Skyborn's bird gun", "people", ["smooth"])
gun("Matchlock pistol", "match", "Europe and Asia", "A short matchlock, clumsy because the match must be kept burning.", ["Japanese bajō-zutsu", "European matchlock pistol"], "pistol1", "match", 1, "unkindled", "Known to every gunsmith", "all", ["smooth"])

# ---------------------------------------------------------------- wheellocks
gun("Wheellock pistol", "wheel", "Germany, 16th century", "The first pistol that could be carried loaded and fired at once: the weapon of the mounted reiter.", ["Puffer, with a ball pommel", "Reiter's long pistol", "Double-barrelled wheellock"], "pistol1", "wheel", 2, "duskbound", "The Duskbound's clockwork pistol", "people", ["smooth"])
gun("Wheellock rifle", "wheel", "Germany and Austria, 16th to 18th centuries", "A hunter's rifle with a wheellock and the first rifled barrels.", ["Jäger wheellock rifle", "Tschinke, a light Silesian bird rifle", "Inlaid hunting rifle"], "riflemuzzle", "wheel", 2, "duskbound", "The Duskbound's hunting rifle", "people", ["rifled"])
gun("Wheellock carbine", "wheel", "Europe, 16th and 17th centuries", "A short wheellock for horsemen.", ["Cavalry carbine", "Combination wheellock axe"], "smoothlong", "wheel", 2, "rimeborn", "The Rimeborn riders' carbine", "people", ["smooth"])

# ---------------------------------------------------------------- snaphances, miquelets, flintlocks
gun("Snaphance", "flint", "Europe, 16th and 17th centuries", "The first flint-and-steel lock, its steel and pan cover still separate.", ["Scandinavian snaplock", "Scottish snaphance pistol"], "smoothlong", "flint", 1, "rimeborn", "The Rimeborn's flint gun", "people", ["smooth"])
gun("Miquelet", "flint", "Spain, the Mediterranean and the Caucasus", "A strong, simple flintlock with its mainspring outside the lock.", ["Spanish miquelet", "Moukahla of North Africa", "Caucasian miquelet"], "smoothlong", "flint", 1, "unkindled", "The desert's flint gun", "people", ["smooth"])
gun("Jezail", "flint", "Afghanistan and Central Asia", "A long, curved-stocked rifle, often handmade, deadly at long range in the mountains.", ["Matchlock jezail", "Flintlock jezail"], "riflemuzzle", "flint", 2, "unkindled", "The desert's long rifle", "people", ["rifled"])
gun("Brown Bess", "flint", "Britain, 1722 to 1838", "The Land Pattern musket: the soldier's smoothbore flintlock with a bayonet, fired in volleys.", ["Long Land Pattern", "Short Land Pattern", "India Pattern"], "smoothlong", "flint", 1, "unkindled", "Known to every gunsmith", "all", ["smooth", "bayonet"])
gun("Charleville musket", "flint", "France, 1717 to 1840", "France's infantry flintlock, carried across Europe and America.", ["Model 1763", "Model 1777"], "smoothlong", "flint", 1, "unkindled", "Known to every gunsmith", "all", ["smooth", "bayonet"])
gun("Long rifle", "flint", "Pennsylvania and Kentucky, 18th century", "A long, slender rifled flintlock with a patched ball, deadly in a hunter's hands.", ["Pennsylvania rifle", "Kentucky rifle", "Hawken plains rifle (percussion)"], "riflemuzzle", "flint", 2, "rootkin", "The Rootkin's long rifle", "people", ["rifled"])
gun("Baker rifle", "flint", "Britain, 1800 to 1840", "The rifle of Britain's green-jacketed riflemen, with a sword bayonet.", ["Infantry Baker", "Cavalry Baker"], "riflemuzzle", "flint", 2, "rimeborn", "The Rimeborn's rifle", "people", ["rifled", "bayonet"])
gun("Jäger rifle", "flint", "German lands, 17th and 18th centuries", "The huntsman's short, heavy rifle, given to light troops.", ["Jäger rifle", "Swiss Stutzer"], "riflemuzzle", "flint", 2, "duskbound", "The Duskbound's hunting rifle", "people", ["rifled"])
gun("Ferguson rifle", "flint", "Britain, 1776", "A breech-loading flintlock rifle: a screw plug drops open with a turn of the trigger guard.", ["Ferguson rifle", "Crespi breech-loader"], "breech1", "flint", 2, "unkindled", "A rare design, found or invented", "invent", ["rifled", "breech"])
gun("Flintlock pistol", "flint", "Europe and the world, 17th to 19th centuries", "The single-shot flintlock pistol, carried in pairs by horsemen, sailors and highwaymen.", ["Holster pistol", "Sea service pistol", "Highland all-metal pistol", "Pocket pistol"], "pistol1", "flint", 1, "unkindled", "Known to every gunsmith", "all", ["smooth"])
gun("Duelling pistols", "flint", "Europe, 18th and 19th centuries", "A matched pair of fine pistols with set triggers, made for the code duello.", ["Cased pair", "Rifled duelling pistols"], "pistol1", "flint", 2, "skyborn", "The Skyborn duellist's pair", "people", ["rifled", "ceremony"])
gun("Blunderbuss", "flint", "Europe, 17th and 18th centuries", "A short gun with a flared muzzle, loaded with shot: the coachman's and the sailor's guard.", ["Blunderbuss", "Blunderbuss pistol (dragon)", "Spring-bayonet blunderbuss"], "scatter", "flint", 1, "tidefolk", "The Tidefolk's boarding gun", "all", ["scatter", "smooth"])
gun("Musketoon and carbine", "flint", "Europe, 17th to 19th centuries", "Short muskets for horsemen, sailors and artillerymen.", ["Musketoon", "Dragoon carbine", "Musketoon of the sea"], "smoothlong", "flint", 1, "rimeborn", "Every rider's carbine", "all", ["smooth"])
gun("Nock volley gun", "flint", "Britain, 1779", "Seven barrels fired at once by one flint: meant for ship's rigging, it broke the shoulders of those who fired it.", ["Nock volley gun"], "scatter", "flint", 2, "tidefolk", "The Tidefolk's rigging gun", "invent", ["volley", "braced"])
gun("Wall gun", "flint", "Europe and Asia", "An outsized musket fired from a fortress wall, resting on the parapet.", ["Amusette", "Chinese jingal"], "longrifle", "flint", 1, "unkindled", "Known to every gunsmith", "all", ["smooth", "braced"])

# ---------------------------------------------------------------- percussion and early breechloaders
gun("Percussion musket", "percussion", "Europe and America, 1830s to 1850s", "Flintlocks converted, or new muskets made, to fire by a percussion cap.", ["Converted musket", "Model 1842 musket"], "smoothlong", "cap", 2, "unkindled", "Known to every gunsmith", "all", ["smooth", "bayonet"])
gun("Minié rifle", "percussion", "Europe and America, 1850s and 1860s", "A rifled musket firing a hollow-based bullet that loads as fast as a smoothbore ball and expands into the rifling.", ["Pattern 1853 Enfield", "Springfield Model 1861", "Lorenz rifle"], "riflemuzzle", "cap", 2, "unkindled", "Known to every gunsmith", "all", ["rifled", "bayonet"])
gun("Whitworth rifle", "percussion", "Britain, 1850s", "A rifle with a six-sided bore and bullet, the most accurate muzzle-loader ever made.", ["Whitworth rifle with a telescope", "Kerr rifle"], "longrifle", "cap", 3, "skyborn", "The Skyborn's marksman's rifle", "people", ["rifled", "scope"])
gun("Dreyse needle gun", "percussion", "Prussia, 1841", "A bolt-action breech-loader: a long needle pierces a paper cartridge to strike its primer.", ["Infantry needle gun", "Needle carbine"], "breech1", "cap", 3, "firebrands", "The Firebrands' needle gun", "people", ["rifled", "breech"])
gun("Chassepot", "percussion", "France, 1866", "A needle-fire bolt-action rifle with a rubber seal: longer-ranged than the Dreyse.", ["Chassepot rifle", "Chassepot carbine"], "breech1", "cap", 3, "unkindled", "Known to every gunsmith", "all", ["rifled", "breech", "bayonet"])
gun("Sharps rifle", "percussion", "America, 1848 to 1881", "A falling-block breech-loader: the lever drops the breech and the cartridge goes in from behind.", ["Sharps carbine", "Sharps 'Big Fifty' buffalo rifle"], "breech1", "cap", 2, "rootkin", "The Rootkin's hunting rifle", "people", ["rifled", "breech"])
gun("Hall rifle", "percussion", "America, 1819", "A breech-loader whose breech block tilts up to load; made with interchangeable parts.", ["Hall rifle", "Hall carbine"], "breech1", "flint", 3, "unkindled", "A design worked out at the drafting table", "invent", ["rifled", "breech"])
gun("Pepperbox", "percussion", "Europe and America, 1830s to 1850s", "A pistol with a cluster of barrels turning round a central axis.", ["Four-barrel pepperbox", "Six-barrel pepperbox"], "revolver", "cap", 2, "duskbound", "The Duskbound's pocket gun", "people", ["volley", "hidden"])
gun("Cap-and-ball revolver", "percussion", "America and Europe, 1836 to 1873", "A revolving cylinder, each chamber loaded with powder and ball and capped behind.", ["Colt Paterson", "Colt Walker", "Colt Navy 1851", "Remington 1858", "Adams revolver", "LeMat, with a shotgun barrel at its heart"], "revolver", "cap", 3, "unkindled", "Known to every gunsmith", "all", ["repeater"])
gun("Derringer", "percussion", "America, 19th century", "A tiny pocket pistol for one or two shots at arm's length.", ["Philadelphia Deringer", "Remington double derringer"], "pistol1", "cap", 2, "duskbound", "The Duskbound's sleeve gun", "people", ["hidden", "double"])
gun("Revolving rifle", "percussion", "America, 1850s", "A rifle with a revolver's cylinder; its chain-fire flash could burn the shooter's front hand.", ["Colt revolving rifle", "Revolving shotgun"], "revolver", "cap", 3, "unkindled", "A rare design", "invent", ["repeater", "rifled"])

# ---------------------------------------------------------------- cartridge guns
gun("Single action revolver", "cartridge", "America and Europe, 1870s", "A six-shooter firing metal cartridges, loaded one by one through a gate.", ["Colt Single Action Army", "Smith & Wesson Schofield", "Remington 1875"], "revolver", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["repeater"])
gun("Service revolver", "cartridge", "Britain, Russia and Europe, 1880s to 1940s", "A double-action revolver that cocks itself with each pull.", ["Webley", "Nagant M1895, which seals its gas", "Enfield No. 2", "Smith & Wesson Model 10"], "revolver", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["repeater"])
gun("Henry and Winchester rifles", "cartridge", "America, 1860 to 1890s", "Lever-action repeaters: work the lever and the next cartridge rises from the tube under the barrel.", ["Henry rifle", "Winchester 1866", "Winchester 1873", "Winchester 1894", "Spencer rifle, fed from the stock"], "lever", "cartridge", 3, "rootkin", "The Rootkin's repeater", "people", ["repeater", "rifled"])
gun("Trapdoor and rolling-block rifles", "cartridge", "America and Europe, 1860s to 1880s", "Single-shot cartridge rifles: a hinged breech or a rolling block, quick and strong.", ["Springfield trapdoor", "Snider-Enfield", "Remington rolling block", "Martini-Henry, with its dropping block", "Mauser 1871", "Gras rifle"], "breech1", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["rifled", "breech", "bayonet"])
gun("Double rifle", "cartridge", "Britain, 19th and 20th centuries", "Two heavy rifled barrels side by side, for the hunter facing a charging beast.", ["Express rifle", "Elephant double rifle"], "longrifle", "cartridge", 3, "rimeborn", "The Rimeborn's beast-stopper", "people", ["double", "rifled", "beast"])

# ---------------------------------------------------------------- bolt-action rifles
gun("Mauser rifle", "bolt", "Germany, 1898 and after", "The Gewehr 98: the strongest, most copied bolt action of all, fed by five-round clips.", ["Gewehr 98", "Karabiner 98k", "Mauser 1893 (Spanish)", "Mauser 1909 (Argentine)"], "boltrifle", "cartridge", 3, "firebrands", "The Firebrands' rifle", "people", ["rifled", "repeater", "bayonet"])
gun("Lee-Enfield", "bolt", "Britain, 1895 to 1950s", "A fast, smooth bolt rifle with a ten-round magazine; trained men fired fifteen aimed shots a minute.", ["SMLE Mk III", "No. 4", "Jungle carbine"], "boltrifle", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["rifled", "repeater", "bayonet"])
gun("Mosin-Nagant", "bolt", "Russia, 1891 and after", "A rugged bolt rifle made by the millions, as at home in the frost as in the mud.", ["M1891", "M91/30", "M44 carbine"], "boltrifle", "cartridge", 3, "rimeborn", "The Rimeborn's rifle", "people", ["rifled", "repeater", "bayonet"])
gun("Springfield M1903", "bolt", "America, 1903", "America's Mauser-pattern rifle, accurate and well made.", ["M1903", "M1903A4 sniper"], "boltrifle", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["rifled", "repeater", "bayonet"])
gun("Arisaka", "bolt", "Japan, 1897 to 1945", "Japan's bolt rifle, with a dust cover over its action.", ["Type 38", "Type 99"], "boltrifle", "cartridge", 3, "skyborn", "The Skyborn's rifle", "people", ["rifled", "repeater", "bayonet"])
gun("Other service rifles", "bolt", "Europe, 1886 to 1945", "The many bolt rifles of the great powers.", ["Lebel 1886, the first smokeless rifle", "Mannlicher M1895, straight-pull", "Carcano", "Krag-Jørgensen", "Schmidt-Rubin, straight-pull"], "boltrifle", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["rifled", "repeater"])

# ---------------------------------------------------------------- shotguns
gun("Side-by-side shotgun", "shotgun", "Europe and America, from the 1850s", "Two barrels side by side, opened at a hinge: the fowler's and the farmer's gun.", ["Fowling piece", "Coach gun", "Lupara, sawn short", "Hammerless double"], "scatter", "cartridge", 3, "rootkin", "The Rootkin's fowler", "all", ["scatter", "double", "breech"])
gun("Over-and-under shotgun", "shotgun", "Europe, from the 20th century", "Two barrels stacked one above the other: a narrower sight for the clay and the bird.", ["Field gun", "Combination gun, a rifle barrel under a shot barrel"], "scatter", "cartridge", 3, "skyborn", "The Skyborn's sporting gun", "people", ["scatter", "double", "breech"])
gun("Pump-action shotgun", "shotgun", "America, 1890s and after", "A sliding fore-end works the action: a repeating shotgun for the hunt and the trench.", ["Winchester 1897", "Ithaca 37", "Remington 870", "Trench gun with a bayonet"], "pump", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["scatter", "repeater"])
gun("Self-loading shotgun", "shotgun", "Belgium and America, 1902 and after", "A shotgun that reloads itself with its recoil.", ["Browning Auto-5", "Saiga"], "pump", "cartridge", 4, "unkindled", "A factory design", "invent", ["scatter", "selfload"])
gun("Punt gun", "shotgun", "Britain and America, 19th century", "A shotgun so huge it is mounted on a punt and fired into whole flocks.", ["Punt gun"], "scatter", "cap", 2, "tidefolk", "The Tidefolk's fowling gun", "people", ["scatter", "mounted"])

# ---------------------------------------------------------------- self-loading pistols
gun("Early self-loading pistols", "pistol", "Germany, 1893 to 1900", "The first pistols to reload themselves: long, toggle-locked and clip-fed.", ["Borchardt C93", "Mauser C96, the 'broomhandle', with a stock-holster", "Bergmann"], "selfpistol", "cartridge", 4, "firebrands", "The Firebrands' clockwork pistol", "people", ["selfload"])
gun("Luger", "pistol", "Germany, 1908", "The Parabellum P08, its toggle rising like a knee with each shot.", ["P08", "Artillery Luger with a long barrel", "Snail-drum Luger"], "selfpistol", "cartridge", 4, "firebrands", "The Firebrands' pistol", "people", ["selfload", "fragile"])
gun("Colt M1911", "pistol", "America, 1911", "A heavy, reliable pistol of Browning's design, carried for over a century.", ["M1911", "M1911A1"], "selfpistol", "cartridge", 4, "unkindled", "Known to every gunsmith", "all", ["selfload"])
gun("Service pistols", "pistol", "Europe and Asia, 1930s to 1950s", "The pistols of the second great war and after.", ["Browning Hi-Power", "Walther P38", "Walther PPK", "Tokarev TT-33", "Makarov", "Nambu"], "selfpistol", "cartridge", 4, "unkindled", "Known to every gunsmith", "all", ["selfload"])
gun("Modern pistols", "pistol", "Europe and America, 1970s and after", "Light pistols of steel and moulded frames, with large magazines.", ["Beretta 92", "Glock 17", "SIG P226"], "selfpistol", "cartridge", 4, "rebuilt", "The Rebuilt's pistol", "invent", ["selfload"])
gun("Machine pistol", "pistol", "Europe, 1930s and after", "A pistol that can fire as a submachine gun.", ["Mauser M712 Schnellfeuer", "Stechkin"], "smg", "cartridge", 4, "rebuilt", "The Rebuilt's sidearm", "invent", ["auto"])

# ---------------------------------------------------------------- machine guns
gun("Puckle gun", "machine", "Britain, 1718", "A flintlock on a tripod with a revolving cylinder of eleven chambers, worked by a crank.", ["Puckle gun"], "crank", "flint", 2, "tidefolk", "A ship's gun, rarely made", "invent", ["mounted", "repeater"])
gun("Volley guns", "machine", "Europe, 15th to 19th centuries", "Many barrels on one carriage, fired together or in a ripple.", ["Ribauldequin", "Mitrailleuse", "Agar 'coffee mill' gun"], "crank", "cap", 2, "unkindled", "Known to every gunsmith", "all", ["mounted", "volley"])
gun("Gatling gun", "machine", "America, 1862", "Six or ten barrels turned by a crank, each firing as it passes the top.", ["Gatling gun", "Gardner gun", "Nordenfelt gun"], "crank", "cartridge", 3, "unkindled", "Known to every gunsmith", "all", ["mounted", "crank"])
gun("Maxim gun", "machine", "Britain, 1884", "The first true machine gun: the recoil of each shot fires the next, belt-fed, water-cooled.", ["Maxim gun", "Vickers gun", "MG 08", "PM M1910"], "hmg", "cartridge", 4, "firebrands", "The Firebrands' war gun", "people", ["mounted", "auto", "cooled"])
gun("Air-cooled heavy machine guns", "machine", "America, 1917 and after", "Belt-fed guns on tripods or vehicles, cooled by air.", ["Browning M1917 and M1919", "Browning M2 .50", "Hotchkiss M1914", "DShK"], "hmg", "cartridge", 4, "unkindled", "A factory design", "all", ["mounted", "auto"])
gun("Light machine guns", "machine", "Europe and America, 1914 and after", "Machine guns light enough for one soldier, fired from a bipod.", ["Lewis gun", "Chauchat", "Bren", "DP-28", "MG 34", "MG 42", "M60", "PKM"], "lmg", "cartridge", 4, "unkindled", "A factory design", "all", ["auto", "braced"])
gun("Rotary machine gun", "machine", "America, 1960s", "A Gatling gun driven by an electric motor, firing up to a hundred rounds a second.", ["Minigun", "Vulcan cannon"], "hmg", "electric", 4, "rebuilt", "The Rebuilt's wall gun", "invent", ["mounted", "auto"])

# ---------------------------------------------------------------- automatics
gun("Early self-loading rifles", "auto", "Europe and America, 1900 to 1940", "The first rifles to reload themselves.", ["Cei-Rigotti", "Mondragón", "Fedorov Avtomat", "SVT-40"], "selfrifle", "cartridge", 4, "unkindled", "A rare design", "invent", ["selfload", "rifled", "fragile"])
gun("M1 Garand", "auto", "America, 1936", "A self-loading rifle fed by an eight-round clip that springs out with a ring when empty.", ["M1 Garand", "M14", "FN FAL", "G3"], "selfrifle", "cartridge", 4, "unkindled", "Known to every gunsmith", "all", ["selfload", "rifled", "bayonet"])
gun("Browning Automatic Rifle", "auto", "America, 1918", "A heavy rifle that fires single shots or bursts from a twenty-round magazine.", ["M1918 BAR", "M1918A2"], "lmg", "cartridge", 4, "unkindled", "A factory design", "all", ["auto", "braced"])
gun("Submachine guns", "auto", "Germany, Italy and the world, 1918 and after", "Short automatic guns firing pistol cartridges: the trench raider's and the gangster's gun.", ["MP 18", "Thompson", "MP 40", "PPSh-41 with its drum", "Sten", "M3 'grease gun'", "Uzi", "MP5"], "smg", "cartridge", 4, "unkindled", "A factory design", "all", ["auto"])
gun("Assault rifles", "auto", "Germany and the world, 1944 and after", "Rifles firing a short cartridge, single shots or bursts, from a thirty-round magazine.", ["StG 44", "AK-47", "AKM", "M16", "Steyr AUG", "FAMAS", "G36"], "assault", "cartridge", 4, "rebuilt", "The Rebuilt's rifle", "invent", ["auto", "rifled", "bayonet"])

# ---------------------------------------------------------------- long-range and anti-armour
gun("Marksman's rifles", "long", "The world, 1850s and after", "Rifles made for the far shot, with lens sights.", ["Sharps with a telescope", "Mosin-Nagant sniper", "Lee-Enfield No. 4 (T)", "Dragunov SVD", "Remington 700"], "longrifle", "cartridge", 3, "skyborn", "The Skyborn's far-shot rifle", "people", ["rifled", "scope", "braced"])
gun("Heavy long-range rifle", "long", "America, 1980s", "A huge self-loading rifle firing a machine-gun cartridge across kilometres.", ["Barrett M82"], "antiarmour", "cartridge", 4, "rebuilt", "The Rebuilt's far rifle", "invent", ["rifled", "scope", "braced", "selfload"])
gun("Anti-tank rifles", "long", "The world wars", "Rifles of great bore made to pierce the armour of early tanks.", ["Mauser 1918 T-Gewehr", "Boys rifle", "PTRD-41", "PTRS-41"], "antiarmour", "cartridge", 4, "firebrands", "The Firebrands' plate-breaker", "people", ["rifled", "braced", "wallbreaker"])
gun("Elephant guns", "long", "Africa and India, 19th and 20th centuries", "Huge single and double rifles firing the heaviest hunting cartridges.", [".577 Nitro Express double", "4-bore muzzle-loader"], "longrifle", "cartridge", 3, "rimeborn", "Hunters of the Lords", "people", ["rifled", "beast", "braced"])

# ---------------------------------------------------------------- air, spring and steam
gun("Girandoni air rifle", "air", "Austria, 1779", "A repeating air rifle with a twenty-ball tube and an iron flask in the stock pumped to great pressure; carried west by Lewis and Clark.", ["Girandoni rifle", "Air cane, a walking stick that fires"], "airgun", "none", 2, "duskbound", "The Duskbound's silent rifle", "people", ["silent", "repeater"])
gun("Steam guns", "air", "Britain and America, 19th century", "Guns firing a stream of balls by steam pressure from a boiler: the Steam tradition's machine gun.", ["Perkins steam gun", "Winans steam gun"], "crank", "none", 3, "unkindled", "The Steam towns' wall gun", "invent", ["mounted", "silent"])
gun("Pressure rifle", "air", "The realm (after the Girandoni)", "The Codex's Steam rifle: a tank filled at a pump or boiler, firing in near silence.", ["Pressure rifle", "Pressure pistol"], "airgun", "none", 2, "unkindled", "Known to every gunsmith", "all", ["silent"])

# ---------------------------------------------------------------- rockets and launchers
gun("Fire arrows and the hwacha", "rocket", "China and Korea, 13th to 16th centuries", "Arrows driven by small powder rockets, launched by the hundred from a cart.", ["Chinese fire arrows", "Korean hwacha cart", "Singijeon"], "rocket", "touch", 1, "skyborn", "The Skyborn's arrow-cart", "people", ["volley", "mounted", "burst"])
gun("War rockets", "rocket", "Mysore and Britain, 18th and 19th centuries", "Iron-cased powder rockets on long sticks; Mysore's rockets inspired Britain's Congreve rockets.", ["Mysorean rocket", "Congreve rocket", "Hale rocket"], "rocket", "touch", 2, "firebrands", "The Firebrands' war rockets", "people", ["burst", "wallbreaker"])
gun("Grenade launchers", "rocket", "The world, 20th century", "Rifle grenades, and short guns that lob a bursting shell.", ["Rifle grenade cup", "M79", "Signal and flare pistol"], "rocket", "cartridge", 4, "unkindled", "A factory design", "all", ["burst", "flare"])
gun("Rocket launchers", "rocket", "The world, 1942 and after", "Tubes carried on the shoulder that fire a rocket to burst against armour.", ["Bazooka", "Panzerschreck", "Panzerfaust, thrown away after one shot", "RPG-7"], "rocket", "electric", 4, "rebuilt", "The Rebuilt's tank-breaker", "invent", ["burst", "wallbreaker", "braced"])

# ---------------------------------------------------------------- artillery
gun("Bombard", "artillery", "Europe and the Ottomans, 14th and 15th centuries", "Giant early cannon of wrought iron staves or cast bronze, firing stone balls at walls.", ["Mons Meg", "Dardanelles Gun", "Pumhart von Steyr"], "artillery", "touch", 5, "firebrands", "The Firebrands' wall-breaker", "tomb", ["wallbreaker", "mounted", "smooth"])
gun("Culverin and falconet", "artillery", "Europe, 15th to 17th centuries", "Long field and ship guns, from the light falconet to the long culverin.", ["Falconet", "Saker", "Demi-culverin", "Culverin", "Swivel gun"], "artillery", "touch", 5, "unkindled", "Known to every gunsmith", "all", ["wallbreaker", "mounted", "smooth"])
gun("Ship and fortress guns", "artillery", "Europe, 17th to 19th centuries", "Smoothbore cannon on wooden carriages, firing round shot, chain shot and grapeshot.", ["Long gun (12- to 32-pounder)", "Carronade", "Napoleon 12-pounder", "Coastal gun"], "artillery", "flint", 5, "tidefolk", "The Tidefolk's broadside", "all", ["wallbreaker", "mounted", "smooth"])
gun("Mortar", "artillery", "Europe and Asia, 15th century and after", "A short, wide gun that lobs bursting shells high over walls.", ["Siege mortar", "Coehorn mortar", "Trench mortar"], "artillery", "touch", 5, "unkindled", "Known to every gunsmith", "all", ["wallbreaker", "mounted", "burst"])
gun("Rifled guns", "artillery", "Europe and America, 1850s to 1900", "Rifled, breech-loading cannon firing pointed shells far and true.", ["Armstrong gun", "Parrott rifle", "Krupp gun", "French 75, which absorbs its own recoil"], "artillery", "cartridge", 5, "firebrands", "The Firebrands' field guns", "people", ["wallbreaker", "mounted", "rifled", "burst"])
gun("Great guns", "artillery", "The world wars", "Howitzers and railway guns firing shells weighing tonnes.", ["Big Bertha howitzer", "Paris Gun", "Schwerer Gustav, a railway gun"], "artillery", "cartridge", 5, "rebuilt", "Raised only by a great city", "invent", ["wallbreaker", "mounted", "burst"])

# ---------------------------------------------------------------- strange and singular
gun("Duck's foot pistol", "odd", "Europe, 18th century", "Several barrels splayed like a duck's foot, fired at once at a crowd.", ["Four-barrel duck's foot"], "pistol1", "flint", 2, "tidefolk", "A ship's officer's gun", "invent", ["volley"])
gun("Blade-guns", "odd", "Europe and India, 16th to 19th centuries", "Weapons that are both blade and gun.", ["Elgin cutlass pistol", "Gun-axe", "Katar pistol", "Sword-pistol", "Pistol-shield (Henry VIII's gun shield)"], "pistol1", "flint", 2, "unkindled", "A rare design", "invent", ["blade"])
gun("Apache pistol", "odd", "France, 19th century", "A pepperbox with a folding knife and brass knuckles, the Paris street gang's weapon. In the realm its knuckles are bronze.", ["Apache revolver"], "revolver", "cartridge", 3, "duskbound", "The Duskbound's street gun", "people", ["hidden", "blade"])
gun("Hidden guns", "odd", "Europe and America, 19th and 20th centuries", "Guns disguised as walking sticks, pens, rings, purses and belt buckles.", ["Cane gun", "Pen gun", "Knife pistol", "Glove pistol", "Kolibri, the smallest gun"], "pistol1", "cartridge", 3, "duskbound", "The Duskbound's secret guns", "people", ["hidden"])
gun("Harmonica gun", "odd", "France, 1859", "A sliding bar of chambers fed sideways through the action, like a harmonica.", ["Jarre harmonica pistol", "Harmonica rifle"], "revolver", "cartridge", 3, "unkindled", "A rare design", "invent", ["repeater"])
gun("Turret and chain guns", "odd", "America and Europe, 19th century", "Guns fed by a turning disc or a chain of chambers.", ["Cochran turret revolver", "Porter turret rifle", "Chain-fed rifle"], "revolver", "cap", 3, "unkindled", "A rare design", "invent", ["repeater", "fragile"])
gun("Gyrojet", "odd", "America, 1960s", "A pistol that fires tiny rockets, weak at the muzzle and stronger as they fly.", ["Gyrojet pistol", "Gyrojet carbine"], "selfpistol", "cartridge", 4, "rebuilt", "A Rebuilt curiosity", "invent", ["silent"])


# ---------------------------------------------------------------- firearms of the realm's own making
# Guns no Earth ever built: they work by the realm's own matter, magic and physics (The Physics of the Realm,
# and the Veins, Resonance and the Pull among the Codex's new mechanics). Each is a full design with its numbers,
# how it is made, and its weakness. How each looks is written in The Look of the Realm.
R = []


def realm_gun(name, people, what, works, numbers, traits, made, weak):
    R.append(dict(name=name, people=people, what=what, works=works, numbers=numbers, traits=list(traits), made=made, weak=weak))


realm_gun("Ember-lock musket", "Firebrands",
          "A smoothbore musket whose lock holds a fire sliver in a black-iron jaw where a flint would be.",
          "Pulling the trigger presses the sliver to the pan; the sliver's heat lights the charge at once. The sliver is never used up, but each shot draws 1 flow from the shooter's core. A magical gun: the stripped and the unawakened cannot fire it.",
          "Harm 24; 1 shot; reload 20 s; range 50 m; 5 kg; heavy recoil; misfires 1 time in 100, rain or not; heard to 300 m",
          ["smooth", "bayonet"],
          "Workshop tier (gunsmithing 25) and enchanting 25. Barrel and stock as any musket; the lock is filed at the gunsmith's bench to hold the sliver in a jaw of black iron (basalt-quenched iron), then the sliver is set at the enchanting table. About 40 real minutes.",
          "A flow-dry shooter cannot fire it; in the frost a fire sliver dims and it misfires 1 time in 10.")
realm_gun("Frostbore rifle", "Rimeborn",
          "A bolt-action rifle with a frost sliver set in a bronze jacket around its barrel, and a mould in the butt for rime shot.",
          "The sliver keeps the barrel cold, so it never overheats however fast it fires. It also freezes water poured into its butt-mould into **rime shot**: bullets of ice that strike as hard as lead and melt within a minute, leaving no ball to be dug out. Rime shot is neither iron nor silver, so it harms players and monsters alike at 14, and chills (the struck move a fifth slower for 5 s). It fires ordinary iron or silver cartridges as well. A magical gun.",
          "Harm 26 with cartridges, 14 with rime shot (and chill); 5 shots; reload 3 s; range 200 m; 4.2 kg; heavy recoil; heard to 400 m (rime shot 200 m)",
          ["rifled", "repeater", "cooled"],
          "Machined tier (gunsmithing 50) and enchanting 25. A bolt rifle built as usual; the bronze jacket is cast at the foundry and sweated onto the barrel; the frost sliver is set in its socket at the enchanting table; the butt-mould is bored at the engineer's bench. About 90 real minutes.",
          "Rime shot melts in a warm pouch: in the demonic lands and desert days it must be made and fired at once. Its sliver dims in great heat.")
realm_gun("Rootcannon", "Rootkin",
          "A light field cannon grown, not cast: a living trunk of ironwood grown over a bronze liner, still putting out leaves.",
          "It fires round shot like any cannon, or **seed shells**: clay shells packed with seeds and an earth sliver's dust, which burst into binding roots over a 4 m circle (everyone inside is held 3 s, as the Bind rune). Its living wood mends a hundredth of its wear every real day in daylight, and it never bursts: an overcharged rootcannon only splits along its grain and heals in a week. Seed shells are magical; round shot is not.",
          "Harm: as a light cannon against walls (strength 10 walls fall in about 30 shots); 1 shot; reload 1 minute with a crew of 3; range 600 m; 200 kg; mounted; heard to 2 km",
          ["mounted", "wallbreaker"],
          "Grown, over a real season. A Rootkin gunsmith (gunsmithing 50) casts the bronze liner at the foundry; a Rootkin farmer (farming 50) plants a young ironwood around it in a gun-grove and tends it for 90 real days, watering and binding it with rootweave as it thickens. It is cut free, bored true at the boring machine, and fitted to a carriage at the wright's yard. Only one can grow in each 10 m of ground.",
          "Fire burns it like any wood; a cut-free rootcannon left unwatered in the desert for a real week cracks for good.")
realm_gun("Tide-harpoon", "Tidefolk",
          "A long harpoon gun on a swivel, its chamber a bronze water-core housing, with a reel of crawler-silk line.",
          "The water core drives a jet that throws the harpoon (iron or silver head) 40 m with a line behind it. It is the one gun that fires underwater at full strength (to 15 m there). A struck beast or monster is held on the line: the reel, cranked or powered, draws it in or holds it to tire (its stamina drains). A magical gun.",
          "Harm 30, and the line holds; 1 harpoon; reload 15 s; range 40 m in air, 15 m under water; 12 kg on its swivel; braced; heard to 50 m",
          ["braced", "beast"],
          "Workshop tier (gunsmithing 25), enchanting 25 and the shipwright's slip for its swivel. The bronze housing is cast at the foundry, the water core set at the enchanting table, the harpoons forged at the forge, the line spun from crawler silk at the spinning wheel. About an hour.",
          "Out of water's reach it is slow: a water core far from any water (the desert's dunes, the high air) refills its jet in 60 s, not 15.")
realm_gun("Gale rifle", "Skyborn",
          "An air rifle whose tank is filled not by a pump but by a light-and-air sliver drawing the wind into it.",
          "The sliver fills the tank from moving air: 20 shots, refilled in 30 s in any breeze (60 s in still air, 2 minutes in a closed cave). It fires iron or silver balls with no flash, no smoke and only a soft crack. A magical gun.",
          "Harm 18; 20 shots a tank; reload 30 s (the tank) or 1 s a ball from its tube magazine; range 120 m; 4.5 kg; light recoil; heard to 20 m",
          ["silent", "rifled"],
          "Machined tier (gunsmithing 50) and enchanting 25. The tank is spun from bronze at the engineer's bench and proved to twice its pressure; the valve is a clockmaker's work; the sliver is set in its intake at the enchanting table. About 70 real minutes.",
          "A punctured tank empties in a hiss and must be mended at the bench; in a gale it overfills and the valve must be bled or it bursts (1 in 20).")
realm_gun("Knell pistol", "Duskbound",
          "A slender pistol with a death-and-decay sliver set in its frame, firing silver or iron balls wrapped in shade-silk.",
          "The shade-silk swallows the flash and the smoke; the sliver lays rot on the shot. A struck target's wound will not close (the rot wound) until it is healed by life magic, and the struck armour decays a season in a moment. A magical gun.",
          "Harm 16, and rot; 1 shot; reload 20 s; range 30 m; 1.2 kg; light recoil; heard to 15 m",
          ["silent", "hidden"],
          "Workshop tier (gunsmithing 25), enchanting 25 and tailoring 50 for the shade-silk patches. About 30 real minutes for the pistol; a pouch of 20 wrapped balls takes 20 minutes at the tailor's table.",
          "Shade-silk is scarce (only shades leave it), so every shot costs; in strong light the rot is a third weaker (dark things lose strength in light).")
realm_gun("Coil gun", "The Rebuilt (the Wire tradition)",
          "A rifle of rings: twelve coils of copper around a bronze barrel, fed from a battery box on the back.",
          "Each coil switches on in turn as the slug passes and off behind it, throwing an iron slug by the Pull alone: no powder, no flash, no smoke, no fouling, only a sharp crack as the slug breaks the speed of sound. Because the Pull draws only iron, a coil gun can throw **only iron**: it is a weapon against players, and it harms monsters at a quarter like any iron shot. Not magical: the stripped may fire it.",
          "Harm 28; 10 slugs a clip; reload 3 s; range 400 m; 7 kg with its battery; medium recoil; heard to 150 m; 40 shots to a charged battery box",
          ["rifled", "selfload"],
          "Factory tier (gunsmithing 75) and signalling 50. The coils are wound at the signal bench from rubber-covered copper wire; the switches are relays timed at the clockmaker's bench; the battery box is built at the signal bench and charged from a dynamo or a storm-catcher. About 3 real hours.",
          "Water in the coils shorts it (it will not fire in rain without its oilskin cover); a flat battery makes it a club; it cannot throw silver at monsters.")
realm_gun("Starsteel needle-gun", "Any people (a master's piece)",
          "A long, thin spring-and-air gun that fires starsteel needles 8 cm long.",
          "Starsteel harms players and monsters in full and pierces armour as a rifle bullet does. The needles are light and fly flat; they do not shatter, so they can be found and fired again. The gun itself may be iron or bronze; only the needles are starsteel.",
          "Harm 22 to anyone; 6 needles in its tube; reload 6 s; range 150 m; 3 kg; light recoil; heard to 30 m",
          ["rifled", "silent"],
          "Machined tier (gunsmithing 50). The needles are drawn from starsteel at a fire-core furnace (starsteel melts only at 2,400 °C) through a graphite die; the spring is a clockmaker's work. A kilogram of starsteel makes 300 needles.",
          "Ruinous to feed: every needle lost is starsteel gone. A town that owns one guards its needles like gold.")
realm_gun("Sun lance", "The Sun tradition (the Skyborn above all)",
          "A long tube of glass lenses and a folding fan of mirrors, gathering sunlight into a burning beam.",
          "Its mirrors gather sunlight into the lenses, which focus it into a beam held on a target for up to 3 seconds at a time: everything along it burns (cloth and wood catch fire, iron glows). It needs no shot and no powder, and it falls dark at dusk, under cloud and in caves. Not magical: the stripped may fire it.",
          "Harm 6 a second of beam (as the Lance rune), setting alight what it touches; held 3 s, then 3 s to cool; range 60 m; 9 kg; braced; heard to 10 m",
          ["braced", "silent"],
          "Workshop tier (gunsmithing 25) and glassmaking 50. The lenses are ground at the gem wheel and glassworks (a flawed lens scatters the beam to half harm); the mirrors are silvered glass on a bronze fan; the tube is copper. About 2 real hours.",
          "Useless at night, under cloud (half harm in thin cloud, none in thick) and underground; a struck lens cracks and must be ground anew.")
realm_gun("Bellshell horn", "Tidefolk",
          "A great spiral horn of bellshell on a bronze bellows-stock, pumped to throw a single held note.",
          "It throws sound, not shot: a cone 10 m long that staggers everyone in it (a push, as Force, momentum and collisions sets out), shatters glass, ice and obsidian at their notes (Resonance), breaks frost wards in 6 s, drives shades out of the cone and stops a heartshard golem for 5 s. Harm to flesh is slight. Not magical.",
          "Harm 5 and stagger; 1 blast; 8 s to pump again; range a 10 m cone; 8 kg; braced; heard to 2 km",
          ["braced"],
          "Workshop tier (gunsmithing 25) and music 50 to tune it. A bellshell (the giant whelk) is cleaned and cut at the gem wheel; the bellows-stock is made at the leatherworker's bench and bronze-fitted at the forge; it is tuned with a fork until it rings true. About 50 real minutes.",
          "It wakes everything within 2 km, including every monster in the caves below; it cannot kill.")
realm_gun("Cinderhose", "Firebrands (the Engine tradition)",
          "A fire-thrower: a nozzle and lance fed by a hose from a tank of blackmarrow on the back, lit by a pilot flame.",
          "A hand pump drives burning blackmarrow 20 m in a stream that clings where it lands and burns there for 30 s. Water only spreads it (The Physics of the Realm). Not magical.",
          "Harm 8 a second while it plays on a target, and burning; a tank of 10 litres gives 20 seconds of fire; refill 1 minute; range 20 m; 25 kg full; heavy; heard to 100 m",
          [],
          "Machined tier (gunsmithing 50) and refining 25. The tank is riveted copper proved to pressure at the engineer's bench; the hose is hard rubber (rubber and sulphur); the light cut of blackmarrow is drawn at the refinery still. About 2 real hours.",
          "A tank pierced by shot sprays its bearer, and a lit tank bursts: 40 harm to the bearer and fire over 5 m. In rain it burns a third as long.")


def to_markdown():
    out = []
    W = out.append
    W("# The Firearms of the Realm")
    W("Every firearm Earth's history has known can be built in the realm: %d firearms in %d families, from the Chinese fire lance to the electric rotary gun, with their variations. Each one belongs to a firearm class that sets its numbers, and each follows the Codex's laws for guns: they are machines held in the hand, built from parts at the workshops, and the metal of the shot decides whom it harms." % (len(F), len(FAMILIES)))
    W("## How firearms work in the realm")
    W("**The laws that hold for every gun.** Iron shot kills players and silver shot kills monsters, each harming the other at a quarter of its strength; starsteel shot harms both in full, but a skyfall's starsteel is rarely spent on shot. Iron armour and shields guard against players' shot, silver against monsters'. Guns fall at death with the rest of a player's gear and decay into shadow after 10 minutes. Anyone may build and fire a gun; no class or people is needed. A gun takes one shard of the Veritas behind the chamber and two runes along the barrel (see Magical guns and The Runes); a gun holding a shard is magical, and the stripped cannot fire it.")
    W("**No recipes, only designs.** As the Codex says of every machine, a gun is whatever its parts make it, and any arrangement that holds together fires. The guns of Earth on this page are **designs**: arrangements of parts that are known to work. A gunsmith learns a design in one of four ways: every gunsmith knows the common ones; others are taught by the gunsmiths of their people; some are found as Forgotten designs in the tombs; and the rest must be **invented**: a player who builds a working arrangement by their own wits learns it, and may save it at the drafting table to copy, teach or sell. So the first to rediscover the machine gun in the realm owns that secret until it spreads.")
    W("**Firearm classes.** Every firearm on this page belongs to a class; the class sets its numbers. The single-shot pistol, the smoothbore long gun (the musket), the revolver, the bolt-action rifle, the rapid-firing gun and the air gun keep the Items tab's numbers; the others fill the gaps. Harm is against a plain iron sword (10), before the grade, the armour and the metal laws.")
    rows = ["| Class | Harm | Shots | Reload | Rate | Range | Weight | Recoil | Wear | Heard to |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k, c in CLASSES.items():
        rows.append("| " + " | ".join(c) + " |")
    W("\n".join(rows))
    W("**Firing.** How a gun lights its charge decides how often it fails and what it needs:")
    W("| Ignition | How it works and fails |\n| --- | --- |\n" + "\n".join("| %s | %s |" % v for v in IGNITIONS.values()))
    W("**Powder.** Two powders fire the realm's guns. **Marrowpowder** (the Codex's black powder, from blackmarrow's heaviest cut) is loud, throws a cloud of white smoke that hides the target and marks the shooter, fouls the barrel (after about 20 shots it must be cleaned with a rod, 10 seconds, or it loses accuracy and may burst), and spoils in damp. **Clearpowder** is refined from blackmarrow's lighter cut with saltpetre at the refinery still: almost no smoke, little fouling, a third more force, and it keeps in damp; but it is dear, and its force bursts any barrel not made of steel. Guns marked with a Cartridge ignition and Machined or Factory tier are built for clearpowder. Air, steam, spring and sun guns use no powder.")
    W("**Shot.** Round ball, cast in moulds, for every muzzle-loader; bullets (conical, the Minié's hollow base, the pointed rifle bullet) for rifles; small shot, buckshot or a single slug for scatterguns; and bursting shells and rockets for launchers and cannon. Each is cast or made at the powder bench in iron or silver, with copper cases for cartridges (the Codex's law: every cartridge needs copper).")
    W("**Heat, fouling and jams.** Every shot heats the barrel. A barrel pushed past its class's pace first loses accuracy, then jams, then, pushed further, bursts, harming its shooter (the Codex's limits on guns). Cooled guns can fire long bursts. Self-loading and automatic guns jam when dirty, sandy or frozen; clearing a jam takes 2 seconds, and a crude gun jams three times as often as a plain one.")
    W("**Recoil and the body.** Each shot costs stamina by its recoil: light (a little), medium, heavy (a fifth of a stamina bar for a musket), braced or mounted. A braced gun fired free-hand throws the shot wild and staggers the shooter; a mounted gun cannot be fired at all without its mount. A broken arm halves aim (The body in battle). Firing on horseback is possible only with pistols, carbines and the Rider's guns.")
    W("**Noise and smoke.** Each class is heard as far as its table says, and monsters below hear it farther (the Codex: gunfire wakes the caves). Smoke from marrowpowder hangs for seconds; a line of musketeers soon cannot see what it fires at.")
    W("**Grades.** Guns come in the Codex's five grades (crude, plain, fine, masterwork, perfect). A grade changes harm and wear points as for every weapon, and also: misfires (a crude gun misfires twice as often, a masterwork half as often, a perfect gun a quarter as often), accuracy at range (a fifth better each grade), and the chance of bursting when overheated (crude three times, perfect never).")
    W("**Traditions.** The Engine tradition burns marrowpowder and clearpowder and makes most of these guns. Steam makes the air, pressure and steam guns; Sun makes the sun lances (Guns of each tradition); Wire adds signal sights, guns locked to their owner's hand, and electric firing; the rebuilt build guns into their implants.")
    W("**Traits.** Some firearms have traits of their own:")
    W("| Trait | What it does |\n| --- | --- |\n" + "\n".join("| %s | %s |" % v for v in TRAITS.values()))
    W("## How players make a gun")
    W("A gun is made by hand at the workshops, stage by stage, in the same hands-on way as a blade (Making weapons and armour by hand). Each stage is a short task whose care decides the gun's grade.")
    W("**The tiers of workshop.** A design needs the workshop of its tier and the gunsmithing skill that goes with it:")
    W("| Tier | What the workshop needs | Skill |\n| --- | --- | --- |\n" + "\n".join("| %s | %s | %s |" % v for v in TIERS.values()))
    W("**The stages:**")
    W("| Stage | Where | What the player does | What it decides |\n| --- | --- | --- | --- |\n"
      "| 1. Stock | Smelter, forge; tanning rack, saw bench | Smelts iron (steel for clearpowder guns, bronze for some cannon) and seasons walnut or another hardwood for the stock | The grade of the metal |\n"
      "| 2. The barrel | Forge and anvil (Hand-forged); boring machine (Workshop and above) | Hand-forged: wraps a glowing iron strip round a mandrel and hammer-welds the seam, keeping the heat in the welding band. Bored: drills a solid bar, holding the drill true as the turning shaft drives it | A straight bore, or a weak seam that may burst |\n"
      "| 3. Rifling | Boring machine with a rifling head | Draws the cutter through the bore again and again, turning it by the twist the design sets | Accuracy at range |\n"
      "| 4. The lock or action | Gunsmith's bench; clockmaker's bench for springs; engineer's bench for machined parts | Files and fits each part: the serpentine, the wheel and its spring, the flint and frizzen, the hammer and nipple, the bolt, the lever, the cylinder that must index true, the gas piston | Misfires and jams |\n"
      "| 5. Stock and furniture | Saw bench and workbench; glassworks; signal bench | Carves the stock to fit its owner's shoulder, fits the sights, the scope's lenses or the Wire sight | Steadiness of aim |\n"
      "| 6. Assembly and regulation | Gunsmith's bench, then a range | Puts it together and fires at a mark, adjusting the sights until the shots fall true | Where the shot lands |\n"
      "| 7. Proof | A proof house or a walled pit | Fires an overcharge. A sound gun is stamped with the proof mark; a weak one bursts, harmlessly for a careful gunsmith behind a wall | Safety; unproofed guns burst twice as often |\n"
      "| 8. Marks, shard and runes | Gunsmith's bench; enchanting table; rune table | Stamps the maker's mark; sets a shard behind the chamber and carves runes on the barrel, if wanted | A magical gun |")
    W("**Time.** A pistol takes about 20 real minutes at the bench, a musket 30, a rifle an hour, a machine gun a real day, a cannon several real days at the foundry with a crew. Several players can share a large job, each adding their hours.")
    W("**Steady work and factories.** As with blades, a gunsmith may set the bench to work steadily at half as long again for one grade below their best. A factory of powered machines (Tier 4) can make plain guns and ammunition by the crate, never above plain; fine, masterwork and perfect guns are made by hand.")
    W("**Ammunition at the powder bench.** Ball and bullets are cast in iron or silver in moulds (silver costs, so cave hunters count every shot). Paper cartridges wrap powder and ball for muzzle-loaders. Metal cartridges need copper drawn into cases on a press, a primer of fulminate (quicksilver at the alchemist's still, with gloves, or quicksilver madness follows), powder and a bullet, seated by a press. Shells and rockets take an iron case, powder and a fuse.")
    W("**Mending.** Guns wear with every shot and decay like any machine. A gunsmith mends wear at the gunsmith's bench; a burst barrel cannot be mended, only replaced.")
    learn = LEARN
    for fid, title, intro in FAMILIES:
        items = [g for g in F if g["fam"] == fid]
        W("## " + title)
        W(intro)
        lines = ["| Firearm | From | What it is | Variations | Class and firing | Traits | In the realm |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for g in items:
            tr = ", ".join(TRAITS[t][0] for t in g["traits"]) or "None"
            land = "" if g["land"].startswith("Known to") else g["land"] + ". "
            lines.append("| **%s** | %s | %s | %s | %s; %s; %s tier | %s | %s%s make; learned from %s |" % (
                g["name"], g["origin"], g["desc"], " · ".join(g["variations"]), CLASSES[g["cls"]][0], IGNITIONS[g["ign"]][0].lower(),
                TIERS[g["tier"]][0].lower(), tr, land, MAKES[g["make"]], learn[g["learn"]]))
        W("\n".join(lines))
    return "\n\n".join(out)


def realm_markdown():
    out = []
    W = out.append
    W("## Firearms of the realm's own making")
    W("Guns no Earth ever built: %d designs that work by the realm's own matter, magic and physics (The Physics of the Realm; the Veins, Resonance and the Pull among the Codex's new mechanics). Each is a design, learned like any other (taught by its people, or invented). The Codex's laws hold for all of them: iron shot for players, silver for monsters; a gun holding a shard or sliver is magical, and the stripped cannot fire it; a sliver is never used up but draws on the shooter's flow. How each one looks is set out in The Look of the Realm." % len(R))
    W("| Firearm | Its people | What it is | How it works | Its numbers | Traits | How it is made | Its weakness |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n" + "\n".join(
        "| **%s** | %s | %s | %s | %s | %s | %s | %s |" % (g["name"], g["people"], g["what"], g["works"], g["numbers"], ", ".join(TRAITS[t][0] for t in g["traits"]) or "None", g["made"], g["weak"]) for g in R))
    return "\n\n".join(out)


if __name__ == "__main__":
    md = to_markdown() + "\n\n" + realm_markdown()
    open(os.path.join(HERE, "firearms_realm_codex.md"), "w").write(realm_markdown())
    open(os.path.join(HERE, "firearms_codex.md"), "w").write(md)
    print(len(F), "firearms of Earth,", len(R), "of the realm,", sum(len(g["variations"]) for g in F), "variations,", len(md), "characters")

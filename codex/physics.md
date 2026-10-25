# The Physics of the Realm

How matter, force, heat, water, air, sound, light, current and magic behave in the realm, with the numbers to build them by. The realm runs on Earth's physics except where its laws, the Hearts of the Veritas and The Darkness say otherwise; every exception is named here.

## The ground rules

**Earth's physics, by default.** Things fall, float, burn, melt, conduct and break as they do on Earth, with Earth's numbers: gravity 9.8 m/s², water 1 kg a litre, freezing at 0 °C and boiling at 100 °C at the ground. A player who knows how the real world works has a head start, which is the Codex's law of Matter: "normal matter behaves normally".

**The realm's exceptions** come from four sources, and only these:

| Source | What it changes |
| --- | --- |
| The lands' local laws | Slowed falls on the heavenly heights, fires that never go out on their own in the demonic lands, frozen things that never decay in the frost, thin magic in the desert |
| The realm's own matter | Materials Earth never had: cloudstone, float-gas, starsteel, blackmarrow, sunderstone, glowdust, shards. Their properties are in the table under Matter |
| Magic | Flow is a form of energy that can push, heat, cool, lift and unmake (The physics of magic, below) |
| The Darkness | He alone breaks any law at will: transmutation, reshaping, weather from nowhere |

**Units.** Metres, kilograms, seconds and degrees Celsius throughout the Codex. Speeds are in metres a second (m/s) here; the Vehicles tab gives speeds against walking.

**What the game truly simulates, and what it approximates.** So that the realm can run for thousands of players on one server, physics is split in three:

| Simulated in full | Simulated simply | Ruled, not simulated |
| --- | --- | --- |
| Players, creatures and vehicles moving and colliding; loose objects (up to 200 within 30 m of any player); projectiles in flight; structural support of every building piece | Water, lava and other fluids on a grid of half-metre cells; heat on a grid of 2 m cells; fire spread from piece to piece; wind as one field per land plus local gusts | Decay, taint, erosion over months, the sky, tides (from the real moon), the Veins of flow |

Away from any player, the realm sleeps: fluids settle, fires burn down by rule, and the next player to arrive sees the result, not the process.

## Gravity, weight, falling and moving

**Gravity** is 9.8 m/s² everywhere but the heavenly heights, where falling bodies (and only falling bodies: not water, not shot) fall as if gravity were half, 4.9 m/s². That is the Codex's "falls are slowed". Above the heavenly heights, the high air is no different; it is the heights' own ground that holds the law.

**Falling harm** comes from the speed of landing, not the height, so anything that slows a fall helps:

| Landing speed | Fall on firm ground (Earth gravity) | Harm |
| --- | --- | --- |
| Under 9 m/s | Under 4 m | None |
| 9 to 15 m/s | 4 to 12 m | Rising from 0 to 50 |
| 15 m/s | 12 m | 50, and a leg may break (1 in 3) |
| 22 m/s | 25 m | 100: death |

Harm rises in a straight line between these speeds. **Softening:** deep water (more than 2 m) takes away 15 m/s from the landing speed, deep snow 8, a haystack or a cloudwool cloak spread 6, mud 4; rolling as one lands (a timed key) takes 3. **Armour** adds its weight to the fall: each 10 kg of armour adds a tenth to falling harm. **The Skyborn** take half falling harm (their gift), and a glider cape caps the landing speed at 3 m/s.

**Walking and running.**

| Movement | Speed | Stamina |
| --- | --- | --- |
| Crouching | 0.8 m/s | None |
| Walking | 1.5 m/s (the Codex's speed 1) | None |
| Running | 4 m/s | 1 a second |
| Sprinting (a few seconds) | 6 m/s | 4 a second |
| Swimming | 1 m/s; 1.5 for the Tidefolk | 1 a second; double in mail, triple in plate |
| Climbing rough rock, trees, ladders | 0.5 m/s | 2 a second |

**Carrying.** Up to 40 kg a player moves at full speed. From 40 to 80 kg, speed falls in a straight line to nothing, and every action costs stamina in proportion. Armour counts in full, but worn armour costs a third less than the same weight in a pack, because it sits on the body.

**Jumping.** A standing jump reaches 0.6 m up; a running jump 2.5 m across. A pack over 40 kg halves both.

**Slopes and footing.** Ground up to 35° is walked; 35 to 50° is climbed at walking cost, slowly; steeper than 50° is climbed only on rough rock or with a rope, and anything set down on it slides. Footing changes grip: ice and wet slate make the player slide a few steps when they stop or turn sharply; mud and sand slow walking by a third; snow by half above the knee; the Ash Sea's drifts by two-thirds.

**Momentum of the body.** A running player cannot stop dead: they slide 1 m on firm ground, 4 m on ice. Turning at a run swings wide. Someone struck while running is knocked further.

## Matter

Every material has a weight (kilograms in a litre: water is 1), a heat at which it melts, burns or boils, and a few behaviours. A thing floats in a liquid if it is lighter per litre than that liquid; a hollow thing (a boat, a barrel, a helmet upside down) floats by the water it pushes aside. The realm's own materials are in bold.

| Material | kg a litre | Melts (or other change) | Burns | Carries current | Drawn by lodestone | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Water | 1.0 | Freezes at 0 °C, boils at 100 °C | No | Yes, a little (salt water well) | No | Expands a tenth when it freezes: burst pipes, split rocks |
| Ice | 0.92 | Melts at 0 °C | No | No | No | Floats with nine-tenths under |
| Pine / oak | 0.5 / 0.75 | Chars from 300 °C | Yes | No | No | Wet wood burns only after drying |
| **Living wood** | 0.8 | Chars from 400 °C | Slowly, and only dead parts | No | No | Mends a hundredth of its wear each day in daylight |
| Stone (granite, limestone) | 2.7 | Melts near 1,200 °C; limestone burns to quicklime at 900 °C | No | No | No | Strong in a pile, weak in a span |
| Basalt | 3.0 | Melts at 1,100 °C (it is cooled lava) | No | No | No | Lava cooling in air makes it |
| Obsidian | 2.4 | Softens at 900 °C | No | No | No | Cooled lava quenched by water; the sharpest edge in the realm, but it chips |
| Glass | 2.5 | Softens at 700 °C | No | No | No | Cracks if heated or cooled fast |
| Brick / clay | 1.9 | Fired at 1,000 °C | No | No | No | Clay shrinks a tenth when fired |
| Iron / steel | 7.9 | Glows at 500, forges at 900 to 1,200, melts at 1,538 °C | No | Yes | Yes | Rusts in wet; loses its temper (hardness) above 300 °C |
| Copper | 9.0 | Melts at 1,085 °C | No | Very well | No | Greens with age |
| Tin | 7.3 | Melts at 232 °C | No | Yes | No | Crumbles to grey powder after a real week below −20 °C (tin pest): frost-land pipes and cans fail |
| Bronze | 8.8 | Melts at 950 °C | No | Yes | No | Copper with a tenth of tin; never rusts |
| Lead | 11.3 | Melts at 327 °C | No | Yes | No | Stops taint; poisons slowly |
| Silver | 10.5 | Melts at 962 °C | No | Best of all | No | Tarnishes |
| Gold | 19.3 | Melts at 1,064 °C | No | Very well | No | Never changes; carries flow (the Codex's conduits) |
| Quicksilver | 13.5 | A liquid; freezes at −39 °C, boils at 357 °C | No | Yes | No | Iron, lead and silver float on it; gold sinks and dissolves into it |
| **Starsteel** | 5.0 | Melts only at 2,400 °C (a fire-core furnace) | No | Yes | **No** | Twice as hard as steel at two-thirds the weight; never rusts; lodestone ignores it |
| **Cloudstone** | 0.4 | Gives off float-gas when heated above 200 °C in a sealed vessel | No | No | No | A pale porous stone full of light and air: it floats on water; ground, it is glowdust |
| **Float-gas** | 0.1 g a litre (air is 1.2) | A gas | **Explosively** mixed with air and lit | No | No | Lifts 1.1 kg for every cubic metre; 1 kg of cloudstone gives 1 cubic metre |
| **Glowdust** | 0.3 | None | No | No | No | Gives a cold light (2 m) for ever |
| **Blackmarrow** | 0.85 | Thick; its light cut boils at 150 °C | Yes, from 250 °C, hot and sooty | No | No | Floats on water and burns there |
| **Sunderstone** (pitchblende) | 9.0 | Warm to the touch in a mass | No | No | No | Taint (Sunderstone, in the Codex) |
| Graphite | 2.2 | Burns only above 700 °C | Barely | Yes | No | Slippery; slows the slow fire in a pile |
| **Lodestone** | 5.0 | Loses its pull if heated red (above 770 °C) | No | A little | It pulls iron | See The Pull |
| **Shards of the Veritas** | 2.6 | Unmelting | No | They carry flow, not current | No | Cannot be broken by force; only fused or set |
| Sulphur | 2.0 | Melts at 115 °C | Yes, with a blue flame and choking smoke | No | No | Powder, the prima materia |
| Saltpetre | 2.1 | Melts at 334 °C | Feeds any fire (it gives air) | No | No | Scraped from cave walls; powder |
| Salt | 2.2 | Dissolves in water | No | No | No | Salted ice melts colder: salt and snow make a freezing mix |
| Ash | 0.6 loose | None | No | No | No | The Ash Sea's drifts flow like a slow liquid |
| Rubber | 1.1 | Softens at 120 °C | Yes, foul smoke | **No: it insulates** | No | The lineman's gloves and wire coverings |
| Bone, horn | 1.9 / 1.3 | Chars | Smoulders | No | No |  |
| Cloth, leather, paper | Light | Chars | Yes | No | No | Wet cloth will not burn |

**Hardness decides what cuts what.** From softest to hardest: lead, tin, gold, silver, copper, bronze, iron, steel, obsidian (but brittle), starsteel. A blade can notch only what is softer than it; a steel blade parried by starsteel dulls. Shards and the Hearts themselves cannot be cut by anything.

## Force, momentum and collisions

**Momentum.** Everything moving carries its weight times its speed. When two things meet, the lighter is thrown back more: a player (80 kg with gear) struck by a charging cinder bull (900 kg) is flung; the bull barely slows. Weight is counted with everything carried and worn.

**Blows and stagger.** Every blow pushes as well as harms. A blow's push is its weapon's weight times its swing; every player has a **footing** that resists it, which rises with their total weight and with a braced stance (holding block, or crouched), and falls on ice, in water and mid-air. A push greater than footing staggers (half a second, no action); twice footing knocks down (a second and a half on the ground). So a hammer staggers where a dagger cannot, a knight in plate is hard to stagger, and a light fighter on ice is easily thrown.

**Collisions with bodies.** Harm from being struck by something large depends on its speed and its weight against the struck body's:

| What strikes | At | Harm to a player | And |
| --- | --- | --- | --- |
| A player's shoulder charge | A sprint (6 m/s) | 5 | Staggers; knocks down a lighter player |
| A horse | A gallop (12 m/s) | 30 | Knocks down; a lance couched at the gallop adds its weapon's harm twice over |
| A cart or coach | A trot (4 m/s) | 20 | Knocks down; a wheel over a body adds 20 |
| A motor car | 15 m/s | 70 | Throws the body 10 m |
| A train | Any speed | 100 | Death |
| A riding beast's own blow |  | As its entry in Creatures of the Realm |  |

Harm rises with the square of speed: a car at half speed does a quarter of the harm. The striking vehicle takes a fifth of that harm to its hull.

**Falling objects.** Something falling on a player harms by its weight and the height it fell:

| Falling thing | From 5 m | From 20 m |
| --- | --- | --- |
| A stone of 1 kg | 4 | 15 |
| A roof tile or brick (3 kg) | 10 | 40 |
| A beam (50 kg) | 60 | Death |
| A wall piece (500 kg and up) | Death | Death |

A helmet takes off its guard from falling-object harm to the head. This is how a collapsing hall kills and how a defender drops stones from a wall.

**Thrown things.** A player throws a 1 kg stone 25 m and a spear 35 m; a flask or a grenade 20 m. Throwing distance halves uphill and with a broken arm.

**Pushing and pulling.** A player can push 150 kg along the ground, more with others (pushes add up), and drag twice that on a sledge. Ropes and pulleys multiply force: a pulley block of two wheels halves the pull, of four wheels quarters it; a winch or a capstan turns a little force into a great one, slowly. Levers obey the law of the lever: a 2 m bar on a stone 0.2 m from the pivot lifts ten times what the player could.

## Projectiles

Every arrow, bolt, stone, ball, bullet and shell is a real object in flight: it leaves at its speed, falls under gravity, slows in the air and drifts in the wind. Nothing hits instantly.

| Projectile | Speed leaving | Flight to 100 m | Drop over 100 m if aimed level | Wind drift over 100 m in a wind of 2 |
| --- | --- | --- | --- | --- |
| Sling stone | 35 m/s | About 4 s, lofted | Cannot reach level: must be lofted | 6 m |
| Arrow (a war bow) | 55 m/s | 2 s | 18 m: aim high | 3 m |
| Crossbow bolt | 50 m/s | 2.2 s | 22 m | 2 m |
| Musket ball (marrowpowder) | 400 m/s | 0.3 s | 0.4 m | 0.5 m |
| Pistol ball | 250 m/s | 0.45 s | 0.9 m | 0.7 m |
| Rifle bullet (clearpowder) | 850 m/s | 0.12 s | 7 cm | 10 cm |
| Air or steam gun | 200 m/s | 0.55 s | 1.4 m | 0.6 m |
| Cannon ball | 450 m/s | 0.25 s | 0.3 m | Barely |

Wind strengths are the realm's 0 to 4 (calm, breeze, wind, gale, storm); drift roughly doubles with each step. Arrows can be seen in flight and stepped away from at long range; bullets cannot. A smoothbore ball wobbles: beyond half its class's range it may stray a metre either way. Rifling spins the shot and keeps it true (The Firearms of the Realm).

**Height and the heavenly heights.** Shot loses less speed in the thin air of the heights and flies a fifth farther. The slowed falls of the heavenly lands do not slow shot.

**Ricochet.** Shot meeting stone, metal or water at a glancing angle (under 20°) skips off at a lower speed with half its harm. Silver shot ricochets less (it is softer and flattens).

**What stops what.** Cover takes harm off a shot until the shot is spent; behind enough of it, nothing gets through:

| Shot | Stopped by wood | Stopped by earth | Stopped by stone or brick | Stopped by iron plate | Stopped by water |
| --- | --- | --- | --- | --- | --- |
| Arrow, bolt | 5 cm | 20 cm | Any | 2 mm (a bodkin point: 3 mm) | 1 m |
| Pistol | 10 cm | 30 cm | Any | 3 mm | 1 m |
| Musket | 15 cm | 50 cm | Any | 3 mm beyond 30 m; 5 mm close | 1.5 m |
| Rifle | 30 cm | 1 m | 20 cm | 8 mm | 2 m |
| Anti-armour rifle | 60 cm | 1.5 m | 30 cm | 25 mm | 2 m |
| Cannon | A wall's strength (The strength of walls) | 3 m | As walls | As walls | 3 m |

Shot that passes through cover keeps the share of its harm the cover did not take. Armour on the body follows the Codex's armour rules on top of this.

**Lofted fire.** Archers, mortars and siege engines can fire high over walls; the shot falls at a steep angle, landing at nearly its leaving speed. Trebuchets throw a 100 kg stone 250 m; ballistae throw a bolt 300 m.

## Structures

The Codex's spans hold (wood 4 m, stone 3 m or 8 m as an arch, iron beams 10 m; glass only in a frame). Beneath them, every building piece carries a load and has a strength, and the realm reckons both all the time.

**Load paths.** Each piece's weight, and everything resting on it, passes down through what holds it up to a foundation or the ground. A piece's **stress** is the load it carries against what it can carry:

| Stress | What happens | What players see and hear |
| --- | --- | --- |
| Under 70% | Nothing | Nothing |
| 70 to 90% | It wears twice as fast | Creaks; dust sifts down; hairline cracks |
| 90 to 100% | It wears five times as fast; a blow may break it | Groans; sagging; visible cracks |
| Over 100% | It fails | It breaks and falls, and what it held is re-reckoned at once: a chain of failures can bring down a whole building in seconds |

**Weights and strengths of pieces (a 1 m piece):**

| Material | Weight | Carries (pressing down) | Carries (as a beam across a span) |
| --- | --- | --- | --- |
| Wood | 40 kg | 4 tonnes | 1 tonne over 4 m |
| Stone | 300 kg | 40 tonnes | 0.5 tonne over 3 m; an arch carries 20 tonnes over 8 m |
| Brick | 220 kg | 25 tonnes | 0.3 tonne over 2 m; an arch as stone |
| Iron beam | 60 kg | 30 tonnes | 6 tonnes over 10 m |
| Glass | 25 kg | Only itself, in a frame | None |

The numbers fall with grade (a crude piece carries four-fifths, a perfect piece a third more), with decay (a piece at half its life carries three-quarters), and with damage.

**Ground.** Foundations stand on what is under them: rock holds anything; firm earth 20 tonnes a square metre; sand 10, and it shifts under a heavy tower; marsh and wet ground 3, so marsh towns stand on driven timber piles; snow holds nothing for long (it settles), and ice melts. The Ash Sea holds nothing at all.

**Heat and structures.** Burning wood loses its strength as it chars (half in 10 minutes of fire); iron beams keep their strength to 300 °C and lose half of it at 600 °C, so a great fire brings down iron-framed halls too; stone spalls and cracks in a fire but stands.

**Weather on structures.** Snow lies on roofs: every 10 cm adds 30 kg to each square metre, so frost roofs are steep and strong. Water undermines: a wall over running water or a leaking pipe loses a tenth of its foundation's strength each month until the water is stopped. Wind pushes on tall, flat things: a storm (4) can tip a tower of wood with no braces.

**Bridges and loads.** A bridge is a structure like any other: what crosses it is its load. A wooden bridge of good make takes a loaded cart (2 tonnes); a stone arch bridge an army; an iron bridge a train. Players and beasts marching in step make a bridge sway (see Resonance in the Codex's new mechanics); breaking step is the old soldiers' rule.

**Digging.** Tunnels follow the same reckoning: rock above a tunnel is a span, so a tunnel wider than 4 m needs timber props (each carries 4 tonnes) or a stone arch, as the Codex says. Rock under the weight of a hill is heavier: below 50 m, props are needed every 2 m. The ground itself is dug and laid in half-metre cells on the same grid as the fluids, with layers, slopes, spoil and the water table as set out under Shaping the land in the main tab.

## Fluids

**Water flows.** Water, lava, quicksilver and blackmarrow are simulated on a grid of half-metre cells: each cell holds a depth, and fluid moves from higher to lower surfaces each moment. So water runs downhill, fills hollows, finds the lowest gap in a dam, and drains from a broken pipe until the pipe is empty or the cellar is full. Rivers and seas are kept topped up by the realm (rain and the springs of the seed), so a river cannot be drunk dry, but it can be **dammed and turned**: a dam raises a lake behind it at the river's flow (a small river fills a hollow of 10,000 cubic metres in a real day), and a cut channel carries water wherever the land falls.

**Flow and force.** Moving water pushes: a current of 1 m/s pushes a swimmer at walking pace and turns a water wheel; 3 m/s (a fast river or a burst dam) sweeps a player off their feet, carries carts away, and wears 1 cm of soil from its bed in an hour. A water wheel's power grows with the water's fall and flow (a small mill stream turns one station; a river weir turns ten).

**Pressure and depth.** Water presses harder the deeper one goes: one more air's weight for every 10 m.

| Depth | What happens to a diver |
| --- | --- |
| 0 to 10 m | Ears ache; nothing more |
| 10 to 30 m | Breath lasts half as long; light is green-blue and dim |
| 30 to 60 m | Only in a diving suit or deep bell; coming up faster than 10 m a minute brings **the bends** (stamina halved and joints ache for a real hour) |
| Below 60 m | Darkness; only the deep bell and submarines go down; a hull not built for it is crushed (a hull's depth is set by its make) |

**Buoyancy.** A thing floats if it weighs less than the water it pushes aside. A player floats with empty lungs only just; with more than 15 kg of metal on them, they sink and must swim up (stamina at double cost) or shed it. Boats float by their hulls: a boat sinks when its load plus the water inside it passes what its hull pushes aside, so overloading and leaks both sink ships, and bailing or pumps keep them up. Salt water carries a fortieth more than fresh.

**Ice.** Water freezes from the top down at 0 °C and below, a centimetre a day at −5 °C, faster in colder air. Ice holds weight by its thickness:

| Ice | Holds |
| --- | --- |
| 5 cm | A player on foot |
| 12 cm | A horse and rider, a sled |
| 20 cm | A loaded cart |
| 40 cm | A war crawler, an army |

Ice over running water is half as strong as it looks. Cracks spread with a sound before it breaks; a player who falls through has 20 seconds before the cold takes their stamina, and the hole is hard to climb out of without a pick.

**Waves and tides.** Waves rise with the wind over open water (calm: none; storm: 6 m), toss boats, and break on shores. Tides follow the real moon: about 2 m between high and low in the water lands, 4 m at full and new moon, so harbours dry out, wrecks surface at low water and sea caves flood at high.

**Lava.** Lava is a thick, slow fluid, a hundred thousand times thicker than water: it creeps at walking pace on steep ground and slower on flat. It sets alight anything that burns within 2 m and kills whatever enters it. In air, its surface cools to a black crust in minutes (walkable after an hour, still hot beneath); when water meets it, both turn at once: the lava to **obsidian** where it was quenched, the water to a burst of steam that scalds within 5 m. Where lava flows from the Cinder Throat it never cools on its own (the demonic lands' law).

**Quicksilver** runs faster than water and beads; iron, lead and silver float on it, gold sinks into it. Its fumes bring the madness (the Codex). In the Underneath it flows in rivers that a boat of iron can cross.

**Blackmarrow** floats on water and spreads in a sheen over it; set alight, a whole pool burns, and water poured on it only spreads it further. Sand, earth or a smothering cloth puts it out.

**The Ash Sea** is not a liquid but behaves like one: its ash slowly flows downhill and closes over what stands still. A player standing still sinks 10 cm a second; one walking does not; anything left there is buried within a real hour. Wide snowshoes or an ashwalker cross it.

## Heat, fire and cold

**Every place has a warmth.** The realm reckons the air's warmth in degrees on a grid of 2 m cells, from the land's mean (the Gazetteer: from −5.8 °C in the frost to 30.8 °C in the demonic lands), the season and hour, the height (6 °C cooler for every 1,000 m up), the weather, and every source of heat nearby. Caves keep the land's yearly mean all year, warming 3 °C for every 100 m deeper (and far faster in the demonic depths, where the rock runs to lava). The Underneath is a still 12 °C.

| Source | Warmth it gives |
| --- | --- |
| A candle | +2 °C within 1 m |
| A campfire or hearth | +15 °C within 3 m, +5 within 6 m |
| A forge in use | +25 °C within 2 m |
| Lava | +40 °C within 3 m; deadly heat inside 1 m |
| A fire core | As a campfire, without fuel |
| A roofed, walled room | Holds a fire's warmth: the whole room takes the hearth's +5 |

**The body and warmth.** A player is comfortable from 10 to 25 °C. Each point of their clothing's warmth (Clothing of the Realm: −2 to +3 for each garment, added up) moves that band 6 °C: warm clothes for cold, cool clothes for heat. Being **wet** counts as 10 °C colder until dried by a fire or a minute in sun; **wind** counts as up to 8 °C colder at a gale.

| Beyond comfort | What happens |
| --- | --- |
| Up to 10 °C too cold | Shivering: stamina refills at half speed |
| 10 to 25 °C too cold | Chill: health drains 1 every 10 s (the frost's law); hands shake (aim and lockpicking worse) |
| More than 25 °C too cold | Freezing: health drains 1 a second; frostbite may take a finger's use (a wound) |
| Up to 10 °C too hot | Sweating: stamina refills at half speed; water drunk twice as fast |
| More than 10 °C too hot | Heatstroke: health drains 1 every 5 s, the screen swims |

The Firebrands and Rimeborn halve the harm of heat and cold respectively (their gifts), which is a band of 12 °C more comfort, not immunity.

**Fire.** Fire needs fuel, heat and air, and spreads by the realm's fire rules:

- **Catching:** a burnable thing catches when its heat passes its burning point (Matter); a torch held to dry wood lights it in 3 seconds, to green wood in 20, to wet wood never until it dries.
- **Spreading:** every second, a burning piece may light each burnable neighbour within 1 m: dry wood and thatch 1 chance in 5, wood 1 in 20, green wood 1 in 60. Wind triples spreading downwind and stops it upwind; rain halves it. A fire in thatch roofs runs through a village in minutes.
- **Burning out:** a wooden piece burns for 10 minutes, then falls to embers and ash; a wooden building fully alight burns for an hour.
- **Smoke** rises and fills rooms from the ceiling down; a player whose head is in thick smoke loses stamina, then health (1 every 2 s), and cannot see past 2 m. Crouching keeps the head below it.
- **Putting out:** water (a bucket puts out one burning piece, a pump a room), sand or earth, a smothering cloth, or taking the fuel away (pulling down the burning piece). Water on burning blackmarrow spreads it.
- **The demonic lands:** fires never go out on their own there (the land's law), only when put out or when their fuel is all ash.

**Metal and heat.** Metal shows its heat by its glow: dull red at 500 °C, cherry red at 750, orange at 1,000, yellow at 1,100, white at 1,300 and above. Iron is forged between orange and yellow; held at white it burns and sparks. A blacksmith reads the colour, and the forging stages are timed by it. Hot metal held without emberskin gloves burns the hand (a burn wound). Quenching in water hardens steel; in oil, less brittle; in brine, hardest and most likely to crack.

**Cold and things.** Water in pipes freezes below 0 °C and bursts them (water grows a tenth as it freezes) unless drained, lagged with felt or warmed; tin crumbles in a long hard frost (Matter); oil thickens and engines need warming; frozen things do not decay in the frost (the land's law); flesh, ink and food keep; glass may crack if a hot thing is set on it.

## Air, height, wind and gases

**The air thins with height.** The realm's ground runs from the sea to Rimehold Peak at 1,800 m. Above 1,500 m stamina refills a tenth slower and fires burn a little cooler. Higher, in the high air of the sky isles (2,500 to 4,000 m) it is cold (−10 °C on a summer's day) and stamina refills a third slower without a breathing mask. Far above, the air thins to nothing long before The Darkness's tower (the Codex): every craft's lift fails and every player's breath fails before 8,000 m, so nothing ever rises higher.

**Lift.** Lighter-than-air craft rise by the weight of air they push aside: hot air lifts 0.25 kg for every cubic metre (it must be kept hot by its burner), float-gas 1.1 kg. So a balloon of 1,000 cubic metres of float-gas lifts a tonne, less its own envelope and basket. As a craft climbs, the thinner air lifts less: a float-gas craft's ceiling is about 4,000 m. Wings lift by speed: a glider needs 10 m/s through the air, which is why it is launched from heights or towed, and why it stalls and falls if flown too slowly.

**Wind.** Each land has one wind at a time (0 calm, 1 breeze, 2 wind, 3 gale, 4 storm), blowing from one direction that turns with weather fronts, plus gusts. In speeds: 0 to 1 m/s, 4, 9, 16 and 25 m/s or more. Wind:

- fills sails (a sailing ship's speed grows with the wind on its quarter, nothing dead ahead; ships tack);
- turns windmills and wind sails (no power in a calm, the most in a gale, broken sails in a storm unless reefed);
- drifts projectiles (Projectiles), carries smoke, gas, sound, scent and fire downwind;
- chills the body (Heat, fire and cold);
- pushes players and light things: at a gale, walking into it is slowed by a third, and on the Wind Stair and the heights a storm can throw a player off a ridge unless they crouch or are roped.

**Gases.** Gases spread through the air and are carried by wind; heavy ones pool in hollows and lower floors, light ones gather under roofs.

| Gas | Where | Weight | What it does |
| --- | --- | --- | --- |
| Choking gas (firedamp and blackdamp) | Pockets in demonic and dark mines and caves | Firedamp light, blackdamp heavy | Firedamp explodes if a flame meets it; blackdamp chokes (stamina then health); a canary falls silent first; a Wire sensor clicks |
| Smoke | Any fire | Light while hot | Blinds, chokes, gathers under ceilings |
| Steam | Boilers, lava meeting water, the frost core meeting fire | Light | Scalds within 5 m of its source (10 harm a second); fogs sight |
| Float-gas | Heated cloudstone | Very light | Lifts; mixed with air and lit, it explodes (a balloon envelope burns in seconds) |
| Sulphur fumes | Burning sulphur, demonic vents | Heavy | Coughing; stamina refills at half speed |
| Quicksilver fumes | Heated quicksilver | Heavy | The madness (the Codex) |
| Spores | Rotbloom, the Bloom | Light | Poison; a spore-mask stops them |

**Breath.** A player holds their breath 30 seconds (three times as long for the Tidefolk) in water, smoke or gas, then begins to drown or choke: health drains 5 a second.

## Sound and light

### Sound

**Sound travels at 343 m/s** in air (four times faster in water, through which it carries far but muffled), so a distant gunshot's flash comes before its crack, and thunder follows lightning by 3 seconds for each kilometre. Every sound has a loudness that sets how far it is heard:

| Sound | Heard to |
| --- | --- |
| Crouched footsteps on soft ground | 2 m |
| Walking in leather / in mail / in plate | 8 m / 20 m / 30 m |
| Speaking / whispering / shouting | 15 m / 3 m / 80 m |
| Blades clashing | 60 m |
| A gunshot | As its class (The Firearms of the Realm), from 20 m (air guns) to 3 km (cannon) |
| A bell | 2 km |
| A collapse, an explosion | 1 to 5 km |

**What changes it.** Wind carries sound twice as far downwind and half as far upwind. Rain and storms halve all hearing. Walls take a share: wood halves a sound, stone quarters it, an earth bank stops it. Snow muffles (two-thirds). In caves sound carries twice as far and echoes, so a shout rings through a whole system. The White Silence carries no sound at all (its own law). Monsters hear farther than players (Moving and sneaking).

### Light

**Daylight and darkness.** Sunlight is the realm's real sun; overcast halves it; dense canopy (the jungle) leaves a tenth at noon. Moonlight at full moon is enough to see by in the open (about 30 m), at new moon nothing. Light falls off with distance: a light source lights strongly to its radius (Everyday things in The Look of the Realm) and dimly to twice it.

**Shadow.** Every solid thing casts a shadow from every light; sneakers stand in shadows (Moving and sneaking). The darker a player's surroundings, the closer another must be to see them.

**Reflection.** Mirrors, polished metal, still water and glass reflect light: a mirror can throw sunlight 1 km as a signal (the heliograph) or dazzle a foe (the Dazzling trait); polished plate glints from far; still water mirrors the sky at a low angle.

**Lenses.** Glass bends light. A convex lens (made at the glassworks and gem wheel) magnifies (spyglasses, scopes: 4 to 10 times), and focuses sunlight to a burning point: a hand lens lights tinder in 10 seconds of sun; the great mirrors and lenses of the Sun tradition melt lead and fire the sun lance. Lenses do nothing by night.

**Underwater light** turns green-blue and dims by half each 10 m; below 60 m there is none.

## Electricity and lightning

The Codex's Electricity section stands (batteries, dynamos, copper wire in jungle rubber, gold for long reach). Its physics:

- **Current needs a loop:** from a source, through what it powers, and back. Break the loop anywhere and everything on it stops.
- **Pressure and flow:** a source pushes current with a strength (a jar cell weakly, a dynamo strongly); thin or long wire resists it and warms; too much current for a wire makes it glow and burn its rubber off.
- **Shorts:** current takes the easiest path. Wet wires, bare wires touching, or a wire across iron let it rush home without doing its work: the source drains fast and the wire may start a fire. Rain shorts bare wire, which is why the Codex wraps it in rubber.
- **Shocks:** a body that closes a loop takes the current: a jar cell's tingle is harmless; a dynamo line strikes for 20 and throws the player back; a town's main line (the Codex's thick cables) kills. Rubber gloves and boots stop it (the lineman's gloves). Metal armour carries current into its wearer, as the Codex says. Water carries it: a wire dropped in a pool strikes everyone in it within 3 m.
- **Magnetism:** current through a coiled wire makes a magnet that pulls iron as lodestone does, but only while the current runs: the start of motors, relays, and the coil gun (see The Pull among the Codex's new mechanics).

**Lightning.** In a storm, a stroke falls every few seconds somewhere within the land. Each stroke strikes the **highest point within 50 m** of where it falls, preferring metal: a spire, a mast, a lone tree, a player in plate on a ridge. A stroke does 60 harm to whoever it strikes and 20 to all within 3 m, sets wood alight, and fuses sand to glass. A lightning rod (a copper or iron rod above a roof, wired to the ground) takes every stroke within 50 m safely to earth. A stroke caught by a rod wired to batteries charges them full: storm-catching towers are a Wire town's trick on the heights.

## The physics of magic

Magic is the realm's second kind of energy. It obeys the first metaphysical principle, **Exchange**: it can push, heat, cool, lift, grow and unmake, but it never makes matter from nothing.

**Flow is energy.** One point of flow is worth about 20 kilojoules: enough to lift 100 kg by 20 m, or to warm 5 litres of water by 1 °C. A Bolt's worth is 5 flow (The Runes). This is why great works need many mages, rituals, shards or the Veins: no single player can heave a mountain.

**Each element moves its own matter,** cheaply, and nothing else:

| Element | Its matter | One Bolt's worth (5 flow) does | A Shape held for a minute does | It cannot |
| --- | --- | --- | --- | --- |
| Fire | Heat, and whatever burns | Lights anything that burns within 25 m; heats a cubic metre of air by 300 °C for a moment | Melts 1 kg of iron or 5 kg of lead | Burn under water; heat starsteel past its melting point |
| Water (and frost) | Water, ice, steam, mist | Moves 1 cubic metre of water 10 m; a frost core freezes a fifth of a cubic metre | Moves 10 cubic metres of water; freezes a strip 1 m wide and 10 cm thick, 10 m long (a river bridged in minutes) | Make water from dry air: in the desert, a water mage can draw only what is there (a litre from damp air, nothing from dry) |
| Earth and nature | Earth, stone, sand, wood, living plants | Hurls a 10 kg stone at 40 m/s | Raises or lowers 2 cubic metres of earth, or half a cubic metre of rock; grows a plant by a week | Move metal, ash or shards: metal is not earth (so iron walls defy earth mages) |
| Light and air | Air, wind, light, lift | Pushes 100 kg back 10 m; a gust of 16 m/s for 3 seconds; light as a lantern for a minute | Lifts 200 kg for as long as it is held; fills a sail with a wind of 2 | Lift anything above 8,000 m |
| Death and decay | Time's wear on what is made and what lives | Ages 1 kg of wood, cloth or iron by a real year | Crumbles half a cubic metre of stone or wood | Touch gold, starsteel or shards, which do not decay |

**Where the energy goes.** A spell's flow ends as heat, motion or change, and the world takes it on: a fire bolt leaves a burning patch; a wave of water leaves the ground wet (and puts out fires); a ward of ice melts in the sun at the ice's own rate; a raised wall of earth stands until dug down, and must be supported like any wall (Structures); a gust carries smoke and arrows. Nothing magical vanishes when the spell ends except a ward's shell and a bind's grip.

**Range and dilution.** A spell's strength holds to its form's range and falls off beyond. Crossing a land's border costs a quarter (Thresholds); casting in the desert costs a fifth (thin magic); casting in a Heart's glow gains (the Codex).

**Meetings of elements** are physical first: fire and water make steam (a fog for 30 s and scalding at the meeting point); frost on water makes ice; lightning (light and air) in water spreads to all in it; earth and water make mud that slows all who stand in it; fire and air make a firestorm that spreads twice as far downwind; light and death and decay cancel each other's bolts. The Codex's How the elements meet in battle sets who overpowers whom.

**Iron and flow.** Iron chokes flow (the Codex): flow cannot pass through more than 2 cm of iron, and a mage wrapped in iron casts at half strength. Gold carries it best; silver carries it well; lead stops it dead (the leaded trait).

## Combinations of matter

The Codex's law of Matter says certain combinations behave differently. These are known, or soon found, by any curious player; many more are kept by the Author for players to discover.

| Combination | What it makes or does | Where it matters |
| --- | --- | --- |
| Water on lava | Obsidian and a burst of scalding steam | Obsidian blades; a way to cross a lava flow (pour water, then walk the crust) |
| Copper and a tenth of tin, melted | Bronze | Bells, cannon, fittings that never rust |
| Iron with a silver inlay | Silvered iron: harms players and monsters at 70% | The Codex's silvered blades |
| Iron and charcoal, worked hot | Steel | Every blade and spring |
| Charcoal, sulphur and saltpetre, ground together | Black powder (the realm's marrowpowder is its heavier kin) | Early guns and blasting |
| Gold dissolved in quicksilver, painted on, then heated | Fire-gilding: gold leaf fused to bronze or silver (the fumes bring the madness) | Ceremony arms, crowns, shrines |
| Salt on snow or ice | A freezing mix colder than ice (to −20 °C) | Ice-houses, frost cellars, cooling a pile in an emergency |
| Quicklime and water | Great heat (a pail boils) | Mortar; a heat source with no fire |
| Float-gas and air, lit | An explosion that burns everything within the cloud | The danger of every balloon |
| Blackmarrow and water | Blackmarrow floats and spreads; set alight, the water burns | Fire-ships, burning moats |
| Cloudstone and a light-and-air sliver | A stone that floats in air, holding 2 kg aloft for each kilogram of stone | The sky skiff's keel, floating lanterns |
| Glowdust and gum | A paint that glows for ever | Way markers, glow screens, the Last Lamp's lens (some say) |
| Graphite and clay, fired | Crucibles that survive the hottest furnace | Melting starsteel |
| Rubber and sulphur, heated | Hard rubber that keeps in frost and heat | Wire coverings, seals, tyres |
| Lodestone rubbed along a needle | A compass needle, pointing to the tower | Every compass |
| Starsteel and silver, folded | A blade that harms players and monsters in full and never dulls | Only The Darkness knows if it is possible: no player has done it yet |

# The Look of the Realm

How everything in the Codex looks, in enough detail to build it exactly: sizes in metres, colours by hex code, shapes, materials and how things move. When the game is built, this is the reference; where it and a picture disagree, this tab and the user's own design sheets win, in that order: the user's sheets first.

## The rules of the look

**The realm is drawn in full 3D with pixel-painted textures** (the user's decision, 25 October 2026, replacing the earlier low-resolution pixel-art drawing in the manner of Project Shadowglass): a real 3D world drawn at the screen's full sharpness, with real light and shadow and a perspective camera, where every model is low-poly and faceted and every surface is coloured by small textures painted texel by texel and read without smoothing. The pixels live in the textures, not in the drawing of the screen. The official Pan and Heilong are the first models made this way and are the standard for all that follow. Every rule below serves that one look.

No voxels (the user's decision, 25 October 2026): building the world or its figures out of cubes was weighed, both as rigid cube parts and as cubes remade every frame, and turned down. Every figure, creature and place is a low-poly 3D model with pixel-painted textures. (The diggable ground is still stored as half-metre cells, as Shaping the land says; its surface is redrawn from them as faceted ground, never as cubes.)

**Models.** Low-poly and faceted on purpose: every face flat-shaded, the shapes kept to what the silhouette needs (a person about 3,000 triangles, a great creature such as Heilong about 9,000). Every model is coloured from one hand-painted texture sheet of its own (256 × 256 for a person, 512 × 512 for a great creature), painted from a limited palette with its light and shade painted in from above (from the upper left for figures), dithered on a 4 × 4 grid only at the edges between steps. Textures are always read nearest-texel, never smoothed, so each texel stays a hard square however close the camera comes. Glowing parts (eyes, runes, embers, Hearts) are patches of their own that glow by themselves. Creatures with long bodies have real skeletons and bend by rules.

**Texel density: 32 to the metre** for the world (ground, walls, buildings, large things): a 1 m wall square is a 32 × 32 texture, a 2 m door 64 texels tall, a half-metre ground cell 16 × 16. Figures and things seen up close are painted finer, about 100 to 200 texels to the metre on faces, hands and held things, so a face reads in close view. Small items keep their icons at 32 pixels. The ground's textures tile and are laid on from three directions (top, front and side), so freshly dug walls and tunnels are painted correctly at once.

**Sizes in the world.** A Kindled stands 1.6 to 2 m (default 1.8 m). The Darkness's shadow form is 2 m tall and 1.8 m wide. A door is 2.2 m, a storey 3 m, a building piece 1 m or 0.5 m. All sizes in this tab are real metres in the world.

**The camera.** A perspective camera (35 degrees of view in third person) circling freely around the player (the Codex's On the screen), looking down at about 20 to 35 degrees; the wheel zooms between 0.3 and 3 times. Drawn at the screen's full resolution, smooth edges allowed. **First person** (the Author's decision, 25 October 2026): rolled in past the closest zoom, the camera passes into the character's head, at the eyes' height, with a field of view of 75 degrees (60 to 90 in the settings), drawn in the same way. The player's hands and what they hold are drawn in the lower part of the view with their textures' every texel showing; looking down shows their own chest, legs, feet and shadow. Walking gives a slight head-bob, switchable off. Rolling the wheel back out draws the camera up and out of the head into third person in half a second.

**Light and shadow.** Real light: a sun or moon, the sky's soft fill, a rim of cool light from behind to keep dark shapes readable, real cast shadows (soft-edged), and point lights (torches, lamps, Hearts, spells) tinted by their colour. The painted light in each texture gives the hard pixel shading; the scene's light lies over it gently, so the painted steps always show. Each material's painted tones come from The Realm's Colours (metal shading steps, the land palettes). Colours are kept true with a gentle film-like tone curve.

**Outlines.** None are drawn over the screen. Shapes are told apart by the rim light, the painted dark edges in their textures and their facets. (The low-resolution pixel drawing with outlines remains a switch on the preview pages, for comparison only.)

**Limited palette.** Every land keeps to its own palette (The Realm's Colours, Biomes) of 6 to 8 colours plus their tones, and every texture in it is painted only from that palette and the colours of what lives there; the screen itself is never snapped to a palette. A player should know the land from its colours alone.

**Dithering.** Inside textures, gradients are painted as a 4 × 4 ordered (Bayer) dither between palette colours, never smooth blends. Smoke, mist, fog and The Darkness's shadow form are soft volumes in the 3D scene; The Darkness's changes of form still fade through a fine pixel dither.

**Motion by rules.** Nothing is hand-animated beyond what the user approves: smoke, water, fire, foliage, cloth and creatures move by rules (animated noise, springs, simple physics, long bodies laid along curves), smoothly, every frame.

**Wind.** One wind per land blows at any time (strength 0 to 4, from the weather). Grass, leaves, cloth, hair, smoke and banners all lean and sway with it, so the whole land moves together.

**Wear, grade and decay.** Every made thing shows its state:

| State | How it shows |
| --- | --- |
| Grade: crude | Lumpy edges, uneven colour, one tone darker; tool marks and hammer dents left in |
| Grade: plain | Clean shapes, even colour, no ornament |
| Grade: fine | Sharper edges, a fourth highlight tone on its best edge |
| Grade: masterwork | A small ornament or pattern of its people; its maker's Mark visible as a 3 × 3 pixel sign |
| Grade: perfect | All of the above and a faint sheen: one highlight pixel that travels slowly along its edge |
| Worn (half its life) | Scratches, rubbed edges, faded colour by one step |
| Near broken (a tenth) | Cracks, rust (Rust #8B4513) or rot spreading from joints, a missing piece |
| Decay by metal | Iron rusts orange-brown; copper greens (#4FA38A); silver tarnishes (#6E6E78); gold and starsteel never change |

**What must never be used.** No smoothed or blurred textures (always nearest-texel), no photographic or hand-painted-illustration textures, no high-poly sculpted detail, no soft focus, no bloom spreading over the screen, no film grain, no whole-screen filter (the user's standing choice), no brass anywhere (the realm has bronze).

## The Darkness, his tower, his throne and Huginn

### The Darkness in shadow form

**Let it be known (the user's word, 25 October 2026): the shadow form now takes the figure of the void form, kept at the shadow form's own size, 2 m tall.** He is the same slender, crownless humanoid of living darkness described under "The Darkness in void form" below (every shape, colour, eye, hollow, flick, fraying and mote as written there), drawn at 2.0 / 2.3 of that figure's size: his head's crown at 2 m, shoulders 0.28 m across, fingers 11 to 15 cm, eyes 2.9 cm long and 5 cm apart, his drifting motes and the low cloud round his feet within the old 1.8 m width. Built by `make_darkness_void.py --shadow`; the preview page `shadow_cloud_preview.html` shows him floating before his throne. The smoke-diamond lines below are kept as the earlier shape, for reference.

- **Shape:** the void form's figure at 2 m (above). He floats, his pointed feet a hand's breadth (8 cm) above the ground, rising and falling 4 cm every 10 s and drifting a few centimetres; the low cloud of motes swirls beneath him. *(Earlier: a tall diamond of churning black smoke, 2 m tall and 1.8 m wide, widest at its middle, his lower point 0.3 m off the ground.)*
- **The smoke (earlier shape, kept for reference):** a soft volume of dark smoke #0A0A0A, grey smoke #3A3A3A only where light catches its edges, churning inward and upward by animated noise. In the figure the smoke lives on as the frayed lower legs, the flicks, the drifting motes and the dark shimmer round his outline.
- **The Stone Wand, his core:** after its design sheet, 0.35 m of hammered pale stone in seven steps (#2E2B27, #4A4640, #6A665E, #8C877E, #A8A398, #B9B3A8, #CEC9BE), the light painted down the middle of each face and dark hammer marks scattered over it: a faceted six-sided pommel (widest 3 cm across, a third of the way up its 4 cm), a narrow eight-sided band, a long six-sided shaft (1.4 cm across) swelling a little towards the top, a small faceted diamond collar, and at the tip a five-pointed star 8 cm across, ridged from a raised centre, front and back (#B9B3A8 at its lit faces). It stands upright at his heart and turns once every 12 s, rocking a few degrees. It is glimpsed through the thinner smoke round it, never fully shown. Once every 4 s it beats faintly gold (#FFD700): the star warms, the smoke round it glows a little, and the stone of the throne warms with it, then all fade.
- **The eyes:** now the void form's narrow golden almonds, set deep in the sockets of the smooth head (colours under "The Darkness in void form"), with only a faint halo. *(Earlier smoke shape: two level bars in his core above the wand, each 7.5 cm by 2 cm, 12 cm apart, at first gold #DBA83D; at the user's word of 25 October 2026 they glow **red** instead: #E8182A, with a soft halo of #C8102E and a faint red breath in the smoke round them.)*
- **Moving:** he drifts rather than walks; all motion is by rules: a slow shallow breath every 6.5 s, a slow searching gaze, the long arms swaying a little, the fingers flexing now and then. Moving, his motes stream back from him like smoke in wind.
- **His sound and light:** where he is, nearby light dims one step and the air stills (the wind drops to 0 within 10 m).

### The Darkness as a cloud of shadow

The user's prompt of 25 October 2026 ("a small, conscious cloud of primordial darkness"), with the Stone Wand kept inside at the user's word. Built in code by `make_shadow_cloud.py` (about 4,470 faceted triangles, one 256 × 256 texture painted texel by texel); the page `shadow_smoke_preview.html` shows him in the front, ¾, side and rear views and a close view of the eyes on a plain grey, and smaller, floating before the original throne in space.

- **Size and shape:** compact: 1.0 m wide and 1.2 m tall, wider through the middle and tapering below, a little lopsided, floating with his middle 1.1 m up and nothing beneath him. No limbs, torso, face, crown, horns or ornament of any kind, and no lightning, flames or runes.
- **The masses:** several irregular faceted masses merged into one (finely faceted, about 1,280 faces to a mass): a dense core round the wand (0.54 m across), four middle masses and eight outer lumps that make the uneven outline. They are painted (on a 512 × 512 texture) with fine square gaps a single texel across (about 1.5 cm), few in the middle layer (18%) and more in the outer lumps (20%) and the core (45%), so the layers show through one another like fine grains of shadow; every surface also thins towards its edges through a fixed 4 × 4 dither, so his middle reads dense and solid and his outline dissolves into the air.
- **Colours:** overwhelmingly black: #010102, #050507, #09090C, #0F0E13, #16141B and #1F1B26 where light catches the contours, with layered bands as if several masses had merged; one texel in a few hundred is dark violet (#1C1228, #2A1A3B).
- **Wisps:** six short curls of shadow, 0.18 to 0.25 m long, from the sides, below and behind (never a pair rising from the top), thick at the root (7 cm) and fraying to a point, curling slowly.
- **Fragments:** 140 fine cubes of shadow (0.6 to 1.7 cm; about one in eight dark violet) stream away from his outline in a slow swirl, rising, up to 0.3 m out over 2 to 4.5 s, shrinking to nothing, then begin again, so a fine dust of darkness always hangs about him.
- **The eyes:** exactly two, narrow and slightly angular, 8.5 cm long and 1.7 cm high, 13.6 cm apart, the outer ends lifted a little and pointed, the inner ends blunt, floating just inside the front of the shadow so their outer tips sink into it. Deep crimson #9B0E1A at the middle, #C8102E and #E3242F towards the edge, a bright rim #F24A52, with deep #5C0710 in the palette for dimming; a soft halo of #E3242F a little larger than each eye and a faint red light that reaches only 0.4 m, colouring a few nearby texels of shadow. They breathe a little brighter and dimmer and blink every 5 to 12 s. Never gold, yellow, orange or white.
- **The Stone Wand, his core:** the wand of "The Darkness in shadow form" (0.35 m, pale hammered stone, the five-pointed star), upright at his heart and turning once every 12 s; it is hidden by the shadow but its gold beat (every 4 s) lights the inner masses, glimpsed through the gaps.
- **Moving (all by rules; the user's word of 25 October 2026: "make that shadow move"):** he floats, rising and falling 5 cm every 10 s, drifting a few centimetres and turning a little. His shadow churns: every point of every mass is pushed about by slow overlapping waves of its own place and the time (up to 3 cm, two scales, the faces staying joined), so the surfaces roll and boil; the middle and outer masses roll slowly round his heart, each at its own pace and some one way, some the other, rising and sinking 4 cm as they go, while each swells and turns on its own rhythm; the core stays still round the wand. The wisps curl and uncurl. The eyes stay over the churning shadow, never buried by it, and are hidden when he is seen from behind.
- **Parts:** each mass, wisp and fragment is its own part with its own pivot, the eyes are their own glowing material, and the wand is its own part, so a game can move them all.

### The Darkness in void form

The user's prompt of 25 October 2026: a primordial figure of living darkness, the absence of light given a shape that only imitates a human one. Built in code by `make_darkness_void.py` (about 1,840 faceted triangles, one 256 × 256 texture painted texel by texel); the preview page `void_form_preview.html` shows him in full 3D on a plain grey, in the front, ¾, side and rear views and a close view of the face.

- **Shape:** 2.3 m tall and unnaturally slender: shoulders only 0.32 m across, a waist 0.15 m across, arms reaching to mid-thigh, hands with five fingers 13 to 17 cm long tapering to points, long thin legs tapering to narrow pointed feet 0.2 m long. No muscle, skin, bone, armour or clothing.
- **Never a crown:** no crown, horns, antlers, halo, wreath, spikes, helmet or ornament of any kind. The head is bare, smooth and hairless.
- **The head:** smooth and long (0.30 m from chin to crown), swept back at the top, no nose, mouth or ears. Two shallow sockets with a faint brow over each; the face is otherwise featureless.
- **The eyes:** narrow almonds 3.3 cm long and 0.8 cm high, 5.8 cm apart, set deep in the sockets with the outer corners lifted a little: bright core #FFF0A8, gold #FFD95C and #F2BE2C, darker gold #C98E14 at the corners, with deep golds #8C5E0A and #4A3005 in the palette for dimming. They glow, with only a faint halo of #F2BE2C the size of the socket, never lighting the face. They are their own part, so their glow can be set apart from the body.
- **The body's colours:** almost wholly black: #020203, #060608, #0B0A0D, #111014, #18171C, #211F26 and #2B2931 for the lit edges, with a few deep-violet texels (#1A1026, #2A1B3D, #3B2656) drifting through him in curling bands like a far nebula.
- **The hollow:** at the centre of his chest, 1.6 m up, a shallow depression 5 cm across and 2 cm deep, its floor pure black (#000000), as if a piece of the world were missing.
- **The dissolving edges:** his outline is a little uneven; small black flicks (3 to 4 cm) lean off his shoulders, the backs of his forearms and his calves. Below the knee his legs fray: holes open on a fixed 4 × 4 dither, until fewer than half the texels remain at the ankle and the feet.
- **The motes:** small cubes of black (#0B0A0D, #111014), a few of violet (#2A1B3D, #3B2656), 1 to 3.6 cm, drift up and out from his shoulders, hands and shins and shrink away within 2.6 to 4.2 s; 36 more swirl slowly round his feet as a low cloud up to 0.4 m. Each mote is its own part on its joint, all sharing one cube shape.
- **Light struggling near him:** a faint dark shimmer, 1 to 2 cm wide, wavers round his outline.
- **The rig:** root, hips, spine, chest, neck, head; per side shoulder, elbow, wrist and a joint for each finger; hip, knee and ankle (28 joints). He moves only by rules: a slow shallow breath every 6.5 s, a slow searching gaze, a slight sway of the long arms, the fingers flexing now and then.
- **His place among the forms:** not yet settled. It is the Author's to say whether this is a form he takes, like Pan and Heilong, or his own true shape.

### The Stone Wand at work

| Move | What players see |
| --- | --- |
| Casting an element | The wand rises to the front of the smoke and flares in that element's colours (Magic, below) |
| Draw, aim, strike, raise, throw, snap recall | Adapted to the cloud later (the user's plan); the wand leaves the core and returns to it, trailing a thread of smoke |
| Transmutation | The changed thing glows black and gold for 1 s: its outline turns #0A0A0A and its body flashes #DBA83D, then settles |
| Stripping | A thread of grey smoke from the wand to the player's chest; their eye-glow goes out; the grey brand burns onto the back of their right hand |
| Teleporting | He collapses inward to a point in 0.3 s with a burst of black smoke; reappears the reverse way |

### The Darkness as Pan

One of the forms The Darkness can take (the user's decision, 25 October 2026): Pan, the old god of the wild, made his. **The official Pan (the user's choice, 25 October 2026) is the retro pixel model**: a slender, pale, long-haired god who feels like a forgotten deity met in a dark gothic forest, built as 3D pixel art in the manner of an old dark 3D RPG. The model is written by fteqw/tools/make\_pan\_pixel.py; the preview page is "Pan, Pixel Model". (The earlier black-legged, two-faced Pan is retired and kept only for reference.)

- **Colours:** the original Pan's own colours (the user's choice, 25 October 2026). Every ramp is built from them, with only darker and lighter steps blended from the same colours so the pixels have room to shade.
- **How he is drawn:** about 3,000 flat-faceted triangles on a tree of joints (hips, chest, neck, head, arms, legs), every surface coloured from one hand-painted 256 × 256 texture, read without smoothing so each texel stays a hard square. The light is painted into the texels from the upper left, dithered on a 4 × 4 grid only at the edges between steps; the scene adds a soft key light. Dark outlines (#0A0A0A) where he stands in front of anything, as for all The Darkness's forms.
- **Size:** 1.92 m to the crown, about 2.0 m to the tops of his horns. Tall, thin and graceful: shoulders 0.36 m across, the waist 0.25 m, long arms and legs, slim hands with long fingers (the middle finger 8.5 cm). No heavy muscle; he stands relaxed, arms loose at his sides.
- **Skin:** pale, never tan: highlight #EFEAE6, the original pale skin #E6DFD8, half shade #D2C8C6, the original cool shade #BDB2B4, shadow #978E90, and the deepest shade #756E70 under the jaw and round the neck. The same pale on every bare part: face, neck, the V of his chest, shoulders, arms and hands.
- **Face:** handsome and masculine, made shorter at the user's request: high cheekbones with a soft hollow beneath, a narrow, elegant jaw, a straight, slightly angular nose (a faceted wedge), a calm, closed mouth (lips #7A6268, shaded #685358). Black straight brows angled down at their inner ends give a quiet menace. Small pointed faun's ears (about 5 cm) swept up and back from beneath the hair.
- **Eyes:** glowing red with no pupils (the user's call): each eye a patch of 8 × 8 texels that glows by itself, the original red (#C3141D) round a bright heart (#EA1823, brightest #D55A61), darker at the edge (#790C12) and rim (#3E0609). The sockets are tinged faintly red, as if lit from within.
- **Hair:** long and black, slightly wavy and untamed, falling past the shoulders to the middle of his back (about 0.55 m below the crown): strands in clusters of #050405, the original #0B0A0C and #141216, catching the light in the original coat's sheen (#1F1C22, lit #2B2730), dark partings between the locks. A cap over the crown with the hairline high on the forehead, a thick half-curtain down the back with a ragged end, and three loose locks behind each ear falling over the shoulders. It never hides the eyes, the beard, the horns or the wreath.
- **Moustache and beard:** a full black moustache over the upper lip, running straight to the corners of the mouth; a short beard on the chin only, from just under the lower lip to the point of the chin (the user's calls), with a small pointed tuft beneath. Hair colours.
- **Horns:** two curved black goat horns, about 0.2 m along the curve, rising from the upper sides of the forehead, sweeping up, then back and a little outwards, tapering to a point; ringed with ridges every four texels, each ridge catching a highlight: tips #050405, #0C0B0D, the original horn #141215, ridges #1F1C22, highlights #2A262E.
- **The wreath:** a sacred woodland crown, not a metal one: twined stems (#0E0B09, the original stem #1A1410, lit #2A201A) ringing the head on the hair, low at the brow and higher behind, set with about forty laurel leaves and ivy among them in the original pine and ivy (#121912, #1E2A1E, #24331F, #2D3B2A, brightest #3D5039, midrib #4A6145), each leaf a folded diamond, and four small clusters of dark berries (#0D0C0E, lit #1F1C22). The horns rise just inside it.
- **Tunic:** a dark pine-green sleeveless tunic (#101710, #1E2A1E, #24331F, #2D3B2A, highlight #3A4D37) from the shoulders to just above the knee, flaring a little below the belt, its hem gently uneven. A V neck shows his pale chest; the neckline and hem are edged with the syrinx's dark woods (#1A1410, #2A180E, #3B2416); stitched seams down each side; soft folds in the skirt.
- **Belt:** weathered leather in the syrinx's dark woods (#0E0805, #22150C, #2A180E, #3B2416, worn #4D2F1D), scuffed and stitched, at the hips, fastened with a toggle of pale bone (#E6DFD8, shade #BDB2B4), its tail hanging at the front.
- **Legs:** a faun's, subtly: furred from beneath the tunic to the ankle in the original goat coat (#060506, #0D0C0E, #161418, sheen #1F1C22, lit #2A262E), a ragged fringe hanging over each knee, the calf curving gently back, tufts at the back of each fetlock, and small cloven hooves (#030203, the original #060506, #0D0C0E, shine #19171B), each of two halves with a split between them.
- **The syrinx and the Stone Wand:** not yet on the new model; when they are added they keep the earlier look (seven dark-wood reeds bound with hair; the Stone Wand, his core, through his belt at the left hip, beating faintly gold).
- **Motion, all by rules:** breath (the chest rising every 4.8 s), a slow wandering gaze, the arms swaying a little.
- **Changing form:** he changes from The Darkness as a cloud of shadow (the user's word of 25 October 2026: "hook this model up to its two transformations"): a smooth crossing of the two forms in 3 s, eased at both ends, with no smoke thrown off: the cloud, its eyes and the wand at its heart fade out as a whole through a fixed 4 × 4 pixel dither in sixteen steps while Pan fades in through the same dither, and back the same way. The cloud floats where Pan will stand, its middle 1.1 m up.

### The Darkness as a lung: Heilong, the black celestial lóng

Another of The Darkness's forms (the user's decision, 25 October 2026): a lung, a long, wingless dragon of the old Chinese kind. **The official lung is Heilong** (the user's prompt "PROJECT: HEILONG", 25 October 2026): an ancient, intelligent, majestic black lóng of the heavens, darkness and storms, built like the official Pan as a low-poly retro model with hand-painted pixel textures. It is the realm's own design, owing nothing to any other dragon. The model is written by fteqw/tools/make\_heilong.py; the preview page is "Heilong, the Black Lóng". (The earlier lung with gold eyes is retired and kept only for reference.)

- **How he is drawn:** about 9,200 flat-faceted triangles, every surface coloured from one hand-painted 512 × 512 texture read without smoothing, the light painted in from above; skinned to a real skeleton: 30 spine bones every 0.3 m from the neck to the tail's tip, the head and its jaw, and three bones in each leg, so he bends into S-curves and coils by rules. Shown in full 3D or as pixel art; outlines #0A0A0A in the pixel drawing.
- **Size:** about 9.6 m from nose to tail: a head of 0.9 m, a neck of 0.20 m radius swelling to 0.30 m at the chest within the first 0.7 m, holding near that to the middle of the body, then tapering through the second half of his length to a slender tail. A little flatter beneath than above.
- **Scales:** obsidian black in tight overlapping rows, each scale a cluster with a dark rim along its lower edge and a light catch along its upper edge: near-black #060609 and #0B0B0F, blue-black #0F121A, charcoal #1A1A20 on the sides, graphite #2C2C33, and rare silver-grey glints (#5A5E66) along the ridge of the back. The top of the body is the darkest, the sides a shade lighter so his shape reads.
- **Belly:** overlapping horizontal plates following the body's curve, one every 7 texels, slightly lighter than the back but never bright: #141418, #1F1F25, #2A2A30, #34343B, edge #44444C.
- **Head:** broad forehead and cranium (0.56 m across), a hard brow ridge over each eye, angular cheeks with three short ridges swept back on each side, a long muzzle that narrows and then rises again to a blunt, bulbous nose with dark nostrils. The look is calm, ancient and sure of its power, not roaring.
- **Eyes:** two large glowing eyes under the brows, dark crimson (the user's call: never gold, yellow, blue or white): rim #2A0306, outer iris #5A050A and #8B0A12, scarlet #B3121B, a bright heart #E0303A, a slit of darker red (#5A050A) for the pupil; the scales round each eye shade to near-black reds (#2A0306, #5A050A) as if lit from within. They glow by themselves and read as two points of red light from far away.
- **Mouth:** the jaw hangs slightly open, breathing; inside dark (#0C0708, #1A1012), a dark tongue (#2A1418). Small pointed teeth along both jaws and two prominent upper fangs (9 cm) in muted ivory and bone-grey (#6E685E, #9E978A, #BDB9B0, #CFC7B4).
- **Antlers:** two long black antlers from the back of the skull, about 1 m, curving up and back, each with three smaller tines rising outwards, the two not quite alike; charcoal-black like blackened wood (#0C0B0E, #17151A, #24222A), grey light along the ridges (#34323B, #45434C), sharp tips.
- **Whiskers:** two long whiskers from the sides of the nose, about 1.4 m, curving out, down and back; black and charcoal (#0B0B0D, #18181C, #2A2A30) with grey highlights (#55585F).
- **Mane:** some seventy long locks from behind the skull and along the top of the neck for about 2 m, lifting off the neck and streaming back and a little to each side as if he swam through wind: #050506, #0B0B0D, #14151B, with blue-black lights (#1E2433, #2C3448). Distinct from the scales, never flame or smoke.
- **Crest:** a low row of small dark fins down the middle of the back from behind the mane to the tail, shrinking as they go (#17151A to #34323B).
- **Legs:** four short, strong legs, the fore pair 1.5 m behind the head and the hind pair 5.1 m behind it, muscular above and narrower below, scaled like the body; each foot has four toes forward and one behind, each with a long curved claw (#0E0E11, #1B1B1F, #2C2C33, highlights #3A3A42 and #6A6A72). Floating, the legs trail back and paddle slowly.
- **Tail:** long and tapering, the scales running unbroken to its end, finished by a tuft of long black hair in the mane's colours.
- **Dark energy:** restrained: a few black motes drift up about his body, and a few sparks of dark crimson (#8B0A12) hang near his eyes. His body seems to drink the light rather than give it.
- **The Stone Wand:** not yet on the new model; when it is added it keeps the earlier look (his core, carried in his right forefoot like a pearl, black in this form).
- **Motion, all by rules:** floating, his whole length flows in slow travelling S-curves, the neck holding the head steady, the jaw breathing, the legs paddling, the head turning slowly; coiled, he lies in a rising spiral, tail outermost, the head raised at its crown.
- **Changing form:** as with Pan, from The Darkness as a cloud of shadow, a smooth crossing in 3 s: the cloud, floating where the dragon's head will be (its middle 1.65 m up), fades out whole through the 4 × 4 pixel dither as the dragon fades in through the same dither, and back again the same way; the dragon's motes and sparks appear only once he is more than half there.

### His tower

A single dark gothic wizard's tower floating in the upper stratosphere above the centre of the realm (the user's decision). Built from these numbers:

- **Size:** 160 m from its root to the tip of its spire; 30 m across at its widest (the great hall's floor). It floats about 30 km up: from the ground it is a thin dark spire (by day) or a shape blotting out stars (by night), drawn on the sky dome, about 40 art pixels tall at the default zoom from the Threshold.
- **Its root:** below the tower hangs a jagged, upside-down crag of black rock (#16141A), 40 m deep, torn as if pulled from the ground, with broken pieces of rock floating around it in slow orbits (the same rule as the throne's debris).
- **Its body, from the bottom up:** a broad base drum (30 m across, 20 m high) with four buttresses; the shaft (22 m across, 70 m high) of black stone with edges in #2B2830, banded every 10 m by a carved string course; four corner turrets that rise beside the shaft and end in needle spires; the great hall at the top of the shaft, ringed with tall pointed windows; above it, the spire (30 m), slim and fluted, trimmed in #3D3946.
- **Windows:** tall lancets, pointed arches, black stone tracery. Only the highest windows ever show light: warm Window light #E8B04A, faint, flickering slowly.
- **The stone:** large blocks, slightly uneven, cracked but never broken; no moss, no birds, no decay (it never decays). Gargoyles at the turret corners have no faces, only smooth stone.
- **Inside:** the throne hall fills the great hall: a round chamber 24 m across, its floor of black stone polished like still water, ribbed vaults rising into darkness, the tall windows looking out on the whole realm below. The throne stands at its centre on three low steps. Shelves of books and the Chronicle's volumes line the lower walls. No torches: the only light is from the windows and from The Darkness's eyes and wand.
- **Being summoned:** a summoned player arrives in a column of black smoke on the hall's floor before the throne.

### The throne

The user's design sheet (in the repository) rules: a throne of jagged black stone slabs, carved ridges and rubble, with broken pieces floating around it that turn, bob and sway slowly. Its seat, armrests and steps keep the heights already built. The stone takes Black stone #16141A with edges #2B2830; the carved ridges catch one highlight step. **The throne stays the original one of the game** (`build_throne()` in `make_darkness.py`, the user's word, 25 October 2026: a code-built rework of it was made and undone); the preview pages show that original throne.

### Huginn, the Dark Crow

A lean raven, 0.6 of The Darkness's figure's scale as built (about 0.65 m from beak to tail tip, a 1.2 m wingspan): near-black glossy feathers (#141218) with a violet-blue sheen (#2E2A3A) on the lit tone, a long wedge-shaped tail, a heavy beak, and glowing crimson eyes (#C8102E, one bright pixel each with a dim crimson pixel around). He perches on the throne's back, turning his head to watch The Darkness, then out over the realm. He beats his wings once every 90 s. He vanishes and appears in a small puff of shadow (a quarter of the size of The Darkness's own).

## The Kindled and the nine peoples

### The body

- **Build:** a real human body (the base mesh rule from the prototype: a full human skeleton, five-fingered hands), low in polygons but with a clear silhouette. Height 1.6 to 2 m; build from slight to heavy on one slider; shoulders, hips and head size on small sliders within human bounds.
- **The head in pixels:** at the default zoom a head is about 8 × 9 art pixels. The face is read from a few pixels: two eye pixels with a highlight, a brow line, a nose shadow, a mouth line. Faces are painted, not sculpted; skin is the player's chosen colour with its four tones.
- **Hair:** chunky locks shaped in the mesh, painted in four tones; it sways with the wind and with movement (springs). Twenty base cuts at arrival, from shaved to waist-long, plus braids, beards and tails.
- **Skin colours:** any human skin tone, and the realm's own: ash grey, pale blue-white, deep bronze. The skin painter (32 texels to the metre on the body) lets a player paint the whole body.

### Marks no skin can hide

| Mark | How it looks |
| --- | --- |
| An awakened core | One pixel in each eye's centre glows in its Heart's colour (fire #D7263D, water #4FD1C5, frost #4A90E2, earth and nature #3FA34D, light and air #F4E9C1, death and decay #2A2433 with a dark rim); in darkness it lights one pixel around it |
| The grey brand (the stripped) | A ring of grey (#9A9A9A) with a broken line through it, 5 × 5 pixels, on the back of the right hand, always shown, even through gloves |
| Implants (the Rebuilt) | Iron (#4B4F55) and copper (#B87333) plates seamed into the skin, rivet pixels around their edge, a signal-blue (#3FD0E0) or lamplight (#F2C14E) point where a part runs on current; shown through any clothing at the joints |
| Outlaw shadow | A darker ring of dither (#2B2B2B) pooling under the player and trailing behind their steps, seen when looked at closely |
| Grave-robber | A grey (#5E5E5E) haze clinging to the hands |
| Attuned (a Heart drawn) | A thin outline of the element's glow colour flickers around the body for one real hour, one pixel wide, at every fourth frame |
| Called (going to awaken) | A soft white light at the chest, and a faint path of light pixels towards the Heart |

### The peoples

No people is a race: dress, ornament and building are chosen, and these are their customs (The Peoples and Their Ways). Each one's silhouette must be recognisable at a distance.

| People | Silhouette | Dress | Ornament and hair | Their buildings |
| --- | --- | --- | --- | --- |
| **Firebrands** | Broad and short-coated, heavy boots, aprons | Short leather coats over red and black, smith's aprons worn as finery, ember-coloured sashes | Iron rings in the ears, soot marks worn on purpose, hair cropped or tied high away from sparks | Black basalt halls, squat and thick-walled, with a forge-fire glowing from a central opening in the roof; roofs of black slate; chimneys everywhere; doors of black iron |
| **Tidefolk** | Loose and light, bare feet, a sash flying | Loose salt-white shirts, blue-green sashes, oilskin coats in weather | Shell beads, sharks' teeth for divers, hair long and salt-stiff or braided with shells | Stilt towns over the shallows: plank walks, round huts of white plaster with conical roofs of shell and thatch; boats tied below every house |
| **Rimeborn** | Bulky in furs, round-shouldered, hoods up | Furs and felted wool in grey, white and ice-blue; crystal-fur hoods | Bone beads, slit snow-goggles of bone, beards and thick braids | Long low stone houses half sunk into the snow, turf roofs, a single smoke-hole, deep cellars; doors carved with knotwork |
| **Rootkin** | Layered, earthy, a cloak of bark plates | Green and brown homespun, leaf embroidery, bark-plate cloaks | Wooden beads, flowers in the hair at festivals, hair long and loose or wreathed | Timber halls grown through with living trees: a great trunk at each hall's heart, its branches the roof beams; round doors; moss on every roof |
| **Skyborn** | Tall and flowing: long robes and sashes that lift in the wind | Long pale robes, white and sky blue, gold thread at the hems; feathered cloaks for ray-riders | Tinted glass eye-shades, gold circlets, hair long and loose to the wind | Tall white towers with open arcades, joined by narrow bridges, gold-tipped roofs, wind-chimes; built to the edge of drops |
| **Duskbound** | Narrow and dark, hoods and veils, a lantern on a staff | Layered black and charcoal, silver clasps, raven-feather trim; shade-silk for the wealthy | Veils, silver rings, hair hidden or bound | Narrow black towers of slate, each with one lamp burning at the top window; steep roofs; iron grilles; hidden doors |
| **The Unkindled** | Practical, hatted, a tool-belt | Sturdy canvas and leather, many pockets, wide hats, dust-scarves; desert robes in the east | Little ornament: a good belt buckle, a watch on a chain | Square houses of dressed stone and iron, flat roofs with water tanks, shuttered windows, numbered doors |
| **The Ashen** | Grey and patched | Grey above all, patched with care, gloves over the brand (or none) | The brand shown or hidden is the whole statement | Whatever stands: other peoples' old houses, mended with grey cloth and grey paint |
| **The Rebuilt** | Angular, implants catching light | Dark work clothes cut to show the implants, goggles, signal-blue lights at the collar | Copper and iron fittings worn as jewellery; the fitter's name engraved on each implant | Iron-framed halls with copper roofs gone green, cables strung between them, electric lamplight at every door, a humming in the walls |

**Banners.** Every town's banner is 1 × 2 m (32 × 64 texels), painted in the pixel painter by its founder, hung from a crossbar, and moves with the wind. A people's custom shows in its border: flame tongues (Firebrands), waves (Tidefolk), knotwork (Rimeborn), leaves (Rootkin), sunrays (Skyborn), a black edge with one gold stitch (Duskbound), a plain border (Unkindled), grey (Ashen), a copper line (Rebuilt).

## The eight lands

The ground is a height field from the seed (cells of 32 m, smoothed and broken into terraced steps of 0.5 m, so slopes read as pixel-art ledges). Each land's colours are its palette in The Realm's Colours; only the land's own colours and what stands in it appear there.

### The forest

- **Ground:** grass in Ground #4E6B32 with tufts as small 3-pixel blades, leaf-litter patches of bark brown, dirt paths worn where players walk often (a path appears after a real day of steady footfall).
- **Trees:** oaks (broad, round crowns 8 to 14 m across, 15 to 20 m tall), birches (slim white trunks with black marks), pines on the hills (dark cones), and the ancient trees of the Old Wood (trunks 4 m thick, roots arching above the ground). Crowns are built of chunky leaf clusters, each cluster a flat-shaded lump that sways with the wind.
- **Undergrowth:** ferns, brambles with red-black berries, bluebells in Bloom, mushrooms in rings.
- **Rock:** grey (#6E6A63) boulders, mossy on their north side; low cliffs along rivers.
- **Water:** clear rivers with pebbled beds visible to 1 m, brown-green deep pools; the river's surface shows a moving band of lighter pixels.
- **Sky:** day #8FC1E3 with chunky white clouds; night #0E1A2B with stars. Sunlight is warm (#F2D27A); shafts of light through gaps in the crowns as dithered columns.
- **Weather:** soft rain, morning mist in hollows, a few storms.

### The jungle

- **Ground:** dark soil and roots (#3B5A2A), always wet, glinting; vines covering stones and ruins.
- **Trees:** canopy giants 40 to 60 m tall with buttress roots like walls, crowns joined into one roof; palms and tree ferns below; hanging lianas.
- **Light:** below the canopy it is dim even at noon: light comes down in a few narrow shafts, the rest is wet shadow (#101A14). Above the canopy, harsh bright sun.
- **Colour:** saturated leaf green #1F7A3A, sudden flowers in red (#C2183C) and violet (#7B2D8B), bright birds.
- **Water:** brown rivers, wide and slow; mist rising off them in the morning; frogs' eyes in the shallows.
- **Weather:** a downpour every afternoon (heavy rain falls as long streaks), steam after.

### The water and the islands

- **The sea:** Sea #1D6F8C near shore, Deep sea #0B2E4A beyond, Open sea #16597A far out; waves are low rolling swells (a moving height on the water mesh) with foam (#F1F7F9) breaking white on reefs and beaches in clusters of pixels. Water is see-through near shore (to 3 m in sand shallows), stepping darker with depth.
- **Shores:** sand #E3C88E, dunes with grass, rock pools, coral (#E07A5F) visible under the shallows.
- **Islands:** rocky, with palms on the warm side and pines on the cold; cliffs streaked white with birds.
- **Sky:** day #9AD1F0, very open; night #0C1C33. The tide visibly rises and falls with the real moon.
- **Weather:** sea fog, squalls, storms with tall waves.

### The frost

- **Ground:** snow #F5F8FA with blue shadows (Ice #BFE3F2 in shadow); wind-carved drifts; footprints stay until new snow falls.
- **Ice:** clear blue ice with dark cracks and trapped bubbles; Deep ice #6FA8C9 in glaciers, layered in bands.
- **Rock:** grey stone #7C838C breaking through the snow on ridges.
- **Plants:** few: stunted pines heavy with snow, frost-grass, lichen in orange on rocks.
- **Sky:** day #D6E6F2, pale; night #0F1A2A with Aurora #6BE3B0 as slow ribbons of dithered light. In Deepfrost and the Darkening the low sun lights only the ridges, the rest is blue twilight.
- **Weather:** snowfall (slow white pixels drifting), blizzards (fast streaks, sight cut to 20 m), ice fog.

### The desert

- **Ground:** sand #D9A85B in dunes that move (ripples drawn in two tones), salt flats cracked into white polygons, canyons of ochre rock #B9783C in layered bands.
- **Shadows:** hard and black-brown (#2B1E14): the desert has the strongest contrast of any land.
- **Plants:** thorn bushes, a few palms at oases, dry grass in the canyons.
- **Sky:** day #A9CFE8, pale and huge, with heat shimmer on the horizon (a waving row of dithered pixels); night #141B2E, the clearest stars in the realm.
- **Weather:** sandstorms (Sandstorm #C79A5B, a moving wall, sight cut to 10 m), dust devils, heat.

### The demonic lands

- **Ground:** black rock #141012 in jagged plates, cracked with red; Ash #8A8580 lying in drifts.
- **Lava:** rivers of Lava #FF9F1C with a crust of dark plates that drift and break, glowing Embers #F26B1D at the cracks; lava lights everything near it orange in the lit tone.
- **Plants:** almost none: black thorn shrubs, red fungus around vents.
- **Sky:** day #5A0F0F (dark red, low cloud), night #1A0505; falling ash always, in grey pixels drifting down.
- **Weather:** ash falls, fire-rain near the Cinder Throat (falling sparks), heat haze over lava.

### The heavenly heights

- **Ground:** pale stone #E8E4DA plateaus with short silver-green grass, white rock in smooth worn shapes, sheer drops to clouds.
- **Clouds:** a sea of cloud (#FFFFFF with Ridge shadow #B8B2A6) lies below the plateaus' edges, moving slowly; the lower lands show through gaps.
- **Plants:** low flowering shrubs, cloudberries, wind-bent trees with white bark.
- **Light:** bright and clean; Morning gold #F6D58E at dawn lasts longer here. Night is only a deep twilight (#2C3557), never black.
- **Weather:** endless wind (always at least 2), sudden mists, light snow on the highest spires.

### The dark lands

- **Ground:** black soil #17151A, grey grass dead and flattened, bones half-buried.
- **Trees:** dead wood #3A3530: bare twisted trees, broken stumps, ashwillows that move at night.
- **Fog:** Black fog #2A2D33 lying low in dithered banks, thicker in hollows.
- **Light:** endless dusk (Sky #1B1D22, Night #08090B); the only colour is the one light, a sickly green-blue #6FCFB8, from the Last Lamp, glowing fungi and the Hollow Heart. Outlines here are pure #0A0A0A.
- **Weather:** still air, fog, sometimes a cold rain that makes no sound.

### Borders between lands

A border is a band about a day's walk across where both lands' palettes mix: ground, plants and sky blend by a dithered fade across the band, and things of both lands grow in it (snowy pines in jungle mist, ash on forest grass). A corrupted land darkens from its edge inward by the same dither over real days.

## The landmarks

The 24 landmarks of the Codex, as they must be built. Where the seed places them is in the Gazetteer; their size and look are fixed here. Each is meant to be seen from far off, so its silhouette comes first.

| Landmark | Size | How it looks | Light and motion |
| --- | --- | --- | --- |
| **The Threshold** (forest) | A ring 40 m across | Thirteen standing stones of grey granite, 4 to 6 m tall, leaning slightly inward, lichen-spotted, with a flat round stone at the centre where players appear; worn rings of footpaths radiate from it; The Darkness's tower stands directly above in the sky | New players arrive in a column of soft white light on the centre stone; the stones' carved lines catch Rune glow #E9C46A faintly at dusk |
| **The Old Wood** (forest) | 2 km of forest | Oaks of 4 m trunks and 30 m crowns, roots arching like doorways, moss over everything, a green-gold gloom; wolf dens under the roots | Light comes through in thin dust-flecked shafts; leaves fall all year |
| **The Glimmerfall** (forest) | A fall 25 to 40 m high | The steepest fall of a river in the inner forest, falling in a white sheet (drawn as stepped foam bands), a pool below, and behind the water a cavern mouth where the Root Heart's green light shows | The falling water is lit green from behind (Glow #A8E6A1), sparkles drifting up in the spray |
| **The Drowned Temple** (jungle) | 60 × 40 m | A Forgotten step-temple of pale stone half sunk in a brown river, its upper tiers above water, vines hanging into the current, stone faces worn blank | The river moves through its doors; fish and lizards in its sunken halls |
| **The Canopy Road** (jungle) | Kilometres, 30 to 40 m up | Great branches of neighbouring trees grown together into a walkway 1 to 3 m wide, mossy, with gaps to leap | Birds flock past at eye level; sunlight floods it above the gloom |
| **The Green Throat** (jungle) | A gorge 1 km long, 80 m deep | A cleft so overgrown that the vines and leaves close over it; inside, dark as night, mist, the sound of water | Pale glowing fungi (a few dim green-blue points) are the only light |
| **The Shattered Isles** (water) | Hundreds of islets over 3 km | Rocky islets and sea stacks, coves, arches; pirate havens with stilt huts and black flags | Sea birds wheel; wrecks lean on the rocks |
| **The Maw** (water) | A whirlpool 200 m across | A great spiral of dark water dropping to a black centre, foam in spiral arms | The spiral turns (one revolution a minute at the edge, faster inward); a low roar |
| **The Pearl Shallows** (water) | 1 km of reef | Turquoise shallows over white sand and coral in many colours, giant clams | Light ripples on the sand below the water (caustics in two tones) |
| **The White Silence** (frost) | A plain 3 km across | Flat ice-plain of utter white, no rock, no tree, the horizon lost in pale sky | No wind sound; snow does not drift; footprints vanish |
| **The Frozen Fleet** (frost) | 12 ships in a glacier | Forgotten ships of strange make (high prows carved with blank faces) locked in blue glacier ice, masts sticking out of the surface | Visible through the ice in Deep ice blue; ice creaks |
| **Rimehold Peak** (frost) | The realm's highest point | A pyramid-sharp peak of grey stone and snow with a snow-plume streaming from its tip; ice cliffs; a Forgotten stair carved halfway up | The plume blows with the wind; at dawn the summit catches gold first |
| **The Glass Flats** (desert) | 2 km across | The crater of the Fall, where the Veritas struck: a shallow bowl of sand fused to glass (#C9E2DA), smooth and cracked in rings around a deeper centre, reflecting the sky; shards at the edges | Blinding glare at noon (the lit tone bleaches to white); the heat shimmer is strongest here |
| **The Sunken City** (desert) | 1 km | Forgotten towers of pale stone half buried, tops sticking out of dunes at odd angles; after each sandstorm a different part is uncovered | Sand pours like water through windows |
| **The Black Wells** (desert) | A dozen pools over 300 m | Pools of black, oily blackmarrow seeping from the ground, rainbow sheen at the edges, stained sand, dead birds | Bubbles rise slowly; a smell shown as faint brown haze |
| **The Cinder Throat** (demonic) | A volcano 600 m high | A black cone with a red glowing crater, lava spilling down one side in a river, a column of smoke and ash always rising | The crater glows and pulses; fire-rain falls near it; small eruptions every real hour |
| **The Ash Sea** (demonic) | 3 km across | A plain of grey ash that moves in slow waves like water, swallowing what stands too long | Its surface rolls (a slow moving height); ash drifts off the crests |
| **The Iron Teeth** (demonic) | 40 spires, 20 to 60 m | Black rock spires like broken teeth, streaked rust-red with ore | Hot wind whistles between them |
| **The Spires of Morning** (heavenly) | Plateaus 300 m above the rest | The highest white plateaus, rising like pillars out of cloud | The first light of dawn hits them gold while all below is still night |
| **The Wind Stair** (heavenly) | A ridge 2 km long | A knife-edge ridge with steps cut by the Forgotten, worn smooth, drops of hundreds of metres on both sides | Wind always 3 to 4; banners and cloaks snap |
| **The Cloud Gardens** (heavenly) | 500 m | Terraces of cloudberry bushes (white berries on silver leaves) on a plateau that drifts in and out of cloud | Cloud passes through at walking height |
| **The Hollow Crown** (dark) | A ring 150 m across | Twelve dead stone spires 30 m tall, curving inward like the points of a crown, around the Hollow Heart at the centre | The Heart's sheen (#2A2433) lights the inner faces; fog pours outward between the spires |
| **The Weeping Fields** (dark) | 2 km | An old battlefield: grey grass, broken Forgotten weapons, rusted armour half sunk, mounds | Shades walk at all hours; the grass is wet with dew that never dries |
| **The Last Lamp** (dark) | A lighthouse 45 m tall | A Forgotten lighthouse of black stone on a rock at the dark coast, its lamp burning the one light (#6FCFB8) | The beam turns once every 20 s, sweeping the fog; the only moving light in the dark lands |

### Further places

- **Sky isles:** broken plateau pieces 20 to 200 m across floating in the high air, grassed on top, roots and rock hanging beneath, slowly bobbing (1 m over a minute); cloudstone glints white in their rock.
- **Isle-turtles:** a sky isle that is a turtle: its head and flippers (5 m) stick out under the grass, moving slowly.
- **Pirate havens:** coves with stilt huts, a tavern of ship's timber, black-flagged ships at anchor, lanterns on poles.
- **Shipwrecks:** hulls on the sea floor, broken in two, weed streaming, fish around them.
- **The deep sea:** black water (#0B2E4A deepening to near black), shafts of light dying within 30 m, the lanterns of leviathans.

## The Hearts, shards, gems, metals and runes

### The seven Hearts of the Veritas

Each Heart is a cluster of long six-sided prisms growing out of the ground at angles, the tallest 8 m, the cluster 6 m across, with smaller prisms around its foot. It is drawn in its two colours: the body in its Heart colour with the four tones, and its Glow colour on the edges facing the viewer and in its heart. It casts its light in steps out to 20 m. Within the 200 m glow, small motes of its glow colour drift upward slowly (one in each 2 m cube of air), and the ground nearby takes a faint tint.

| Heart | Colours | Its own shape | Its motes |
| --- | --- | --- | --- |
| The Ember Heart (fire) | #D7263D, glow #FF6B6B | Jagged, splintered prisms, black at the roots where they grow from basalt; heat shimmer above | Sparks that rise and wink out |
| The Tide Heart (water) | #4FD1C5, glow #A7F3EC | Smooth, rounded columns like worn sea-glass, always wet, water running down them | Bubbles that rise even in air |
| The Rime Heart (frost) | #4A90E2, glow #BDE0FE | Long clear needles with frost feathers on them; the ground about it frozen in a ring | Slow snowflakes |
| The Root Heart (forest) | #3FA34D, glow #A8E6A1 | Tall straight prisms grown through with roots and moss; behind the Glimmerfall, in its cavern | Pollen-like specks, drifting sideways |
| The Vine Heart (jungle) | #2E8B57, glow #7FD8A6 | Prisms leaning like trees, vines climbing them, flowers opening at their foot | Tiny glowing seeds |
| The Dawn Heart (heavenly) | #F4E9C1, glow #FFF8DC | Slender, very tall prisms, almost white, catching gold at dawn and dusk | Feather-like flecks of light |
| The Hollow Heart (dark) | #0D0B10, sheen #2A2433 | Black prisms that swallow light, only their edges catching a violet sheen; in the Hollow Crown | Motes of darkness that dim what they pass |

**Drawn from (dimmed).** For an hour after a player draws from it, the Heart's glow steps down one tone and its motes thin to half. **In its black sleep:** the Heart turns black like the Hollow Heart and its motes stop.

**A Heart's kin, by sight.** How many kin a Heart has shows from afar. **Guttering:** its glow shrinks to 100 m and flickers, thin lines of darkness run through its prisms like cracks, and only a few motes rise. **Steady:** as described above. **Bright:** a second, fainter ring of light lies on the ground at the edge of its glow. **Blazing:** a faint column of its glow colour rises 30 m into the sky above it, dithered, seen from 2 km away.

**A Heart's temper, by sight.** **Radiant:** its light is soft and warm, its motes drift slowly, and its land's own flowers grow thick at its foot (fire-lilies, sea-pinks, frost-roses, bluebells, orchids, cloudberry blossom, pale moonflowers). **Calm:** as described above. **Troubled:** its light flickers in an uneven pulse and its motes swirl instead of rising. **Bitter:** its light turns hard, a dull red-dark edge (Bitter edge #6B1E24) runs along every prism, the ground within 10 m is bare and cracked, and its motes fall instead of rise.

**Awakening.** When an unawakened player lays a hand on a Heart, a splinter of light (one pixel wide, in the Heart's glow colour) leaves the nearest prism and passes into their chest; their eyes kindle with the same colour, one pixel each; the Heart dims one step for a moment. **Stripping** reverses it: the grey thread from The Darkness's wand carries a single mote out of the stripped player's chest, and somewhere in the realm the Heart it came from brightens for a second.

**Dreams.** A dream plays on the screen as a short pixel-art scene in the Heart's own colours only, its edges fading into black, with no words but those the dream itself shows; it ends by fading to the Heart's glow colour, then to the player's waking view.

**The Veritas itself** is seen only in dreams, in the deep memory-glass of the Glass Flats, and at the Reforging, if it ever comes: a faceted stone the size of a head, burning white (Veritas white #F8F8FF), with each of its facets flashing one of the seven Hearts' colours in turn as it turns.

### Shards

- **Sliver:** a splinter 3 cm long (1 art pixel wide, 2 long in hand), its Heart's colour, faint glow.
- **Shard:** a clean prism 6 cm long with a pointed end, glowing.
- **Heartshard:** a double-ended prism 10 cm long, its glow lighting its holder's hand; in the Underneath they grow in clusters out of the black glass like frost.
- **Set in a weapon or jewel:** the shard shows as a 2 × 2 or 3 × 3 pixel stone in its colour with one glow pixel; the runes around a set shard glow in its colour when it is used.

### Gems

Cut gems are drawn as a few pixels with a sharp highlight: rough gems are lumpy and matte, cut gems have a two-pixel highlight that sparkles (moves) as the viewer turns. Colours from The Realm's Colours (Gemstones).

| Gem | How it looks |
| --- | --- |
| Garnet | Deep red (#7B1E2B), round cut, dark |
| Amber | Honey-gold (#FFB000), cloudy, sometimes a tiny insect inside (one dark pixel) |
| Onyx | Banded black (#111111) and white (#F2F2F2) in flat layers, cut as a cameo or a flat stone |
| Sapphire | Deep blue (#0F52BA), clear, a bright star highlight |
| Opal | Milky white (#EDEDF2) with flashes of teal-green (#7FE3D0) that shift pixel by pixel as it turns |
| Moonstone | Pale blue-white (#CFE3F7) with a soft blue glow (#9CC7F0) that floats inside it |
| Quartz, amethyst, topaz, emerald | Clear six-sided points or cut stones in their colours |
| Pearl, black pearl | Round, with a soft one-pixel sheen; never faceted |
| Jet | Black and glossy, carved |
| The Tear of the Forgotten | A clear teardrop (#E8EEF2) the size of a thumb, a faint slow pulse of white within |

### Metals

Each metal is drawn in its four-step ramp (The Realm's Colours, metal shading steps). Ore is rock with veins and specks of the metal's colour; ingots are trapezoid bars 20 × 6 × 5 cm stamped with the smelter's Mark.

| Metal | As ore | As metal |
| --- | --- | --- |
| Iron | Rust-red speckled rock | Dark grey #5B5E63, dull |
| Copper | Green and blue stained rock | Warm orange-brown #B87333; goes green with age |
| Tin | Dark brown-black crystals | Pale grey #A7A9AC, soft shine |
| Lead | Heavy grey cubes (galena) | Dull blue-grey #4F5359 |
| Silver | Grey rock with white threads | Bright #C0C0C8; tarnishes to #6E6E78 |
| Gold | Glinting yellow flecks in quartz | Rich #D4AF37, highlight #F6E27F; never tarnishes |
| Bronze | Not an ore: made | Warm #A97142, greens like copper |
| Quicksilver | Cinnabar, bright red (#B22222) crystals | A mirror-bright liquid (#C7CDD3) that runs and beads |
| Starsteel | From fallen stars: pitted black-silver lumps in craters | Blue-silver #8FA6C8 with a pale glint #E6F0FF that never dulls |
| Blackmarrow | A black, oily seep | A thick black liquid with a rainbow sheen |
| Sunderstone | Pitchblende: black, heavy, greasy-shining | Never refined to a metal: fuel slugs are small dark cylinders in lead casks |

### Runes

Runes are angular marks of straight strokes, each fitting a 5 × 5 pixel square when carved small and scaling up on stone. Carved runes are cut lines one pixel deep (a shadow pixel and a lit pixel along each stroke). Carved runes glow faintly when idle and flare when used, along their strokes, in the colours The Runes sets: spell runes in the caster's element colour, craft and oath runes in rune gold #E9C46A, seal and ward runes in ward shimmer #D8E2FF, machine runes in signal blue #3FD0E0, way runes in moonlight #C9D6E8. Craft and way runes (the Forgotten's lesser writing) have no frame and are made of short strokes only. The four families differ at a glance: **spell runes** have a curved stroke (the only curves in rune-writing), **machine runes** sit in a square frame, **seal runes** in a circle, **oath runes** are always written in pairs joined by a line. The Darkness's law-runes (the ring at a region's edge) are black and gold, and larger than any rune players can carve.

## Magic

### Each element's look

Every spell is drawn in its element's three colours (The Realm's Colours, Magic): a bright core, a body, and an edge, as chunky pixel shapes, never smooth particles. Spell effects are stepped at 12 frames a second and light their surroundings in their body colour.

| Element | Colours (core, body, edge) | How its magic moves | Its signature shapes |
| --- | --- | --- | --- |
| Fire | #FFD166, #F77F00, #D62828 | Flickers upward, licks and spreads, leaves black scorch on what it touches | Tongues of flame, sparks, embers that fall glowing and darken |
| Water | #E0FBFC, #4FD1C5, #1B6F8A | Flows, splashes, beads and runs off | Waves, drops, rings on surfaces |
| Frost (the frost core's water) | #FFFFFF, #BDE0FE, #4A90E2 | Grows outward in crystals, cracks, then shatters | Ice spikes, frost ferns on surfaces, falling glitter |
| Earth and nature | #C9E4A6, #6A994E, #5C4033 | Heaves, cracks and grows; roots and stone push up from the ground | Rock slabs, thorned vines, leaves, dust |
| Light and air | #FFFFFF, #FFF3B0, #A9D6E5 | Flashes, gusts and spirals; bends light and lifts things | Rays, rings of wind (drawn as curved lines of pale pixels), lightning (#F4F8FF, edge #CDE7FF) as jagged three-pixel bolts |
| Death and decay | #8E8A99, #3B3346, #0F0D12 | Seeps, creeps and withers; colour drains from what it touches | Grey-violet mist, black tendrils, rust and rot spreading |
| Healing (life) | glow #B8F2C9, edge #6FCF97 | Rises gently from the wounded, closing wounds as small green pixels | Soft motes rising, a pale ring at the feet |

### Casting

- **With a staff:** the staff's shard flares; the carved runes along its shaft light from the hand upward one by one, in the element's colour; the spell leaves from the staff's head.
- **By hand (a core's own magic):** the hands glow in the element's body colour, the eye-glow brightens one step, and the spell leaves from the palm.
- **Flow spent:** the caster's eye-glow dims one step for each fifth of flow spent and fills again slowly.
- **Rituals:** a circle of runes laid out on the ground, each lighting in turn as the ritual proceeds; at completion all flash and a column of the element's light rises for 2 s.
- **Miscasting:** the spell sputters: the element's colour flares wrong (a burst of its edge colour), and the backfire (burns, ice on the caster, roots grabbing their feet, a blinding flash, grey rot on the hand) shows on the caster.
- **Where magic is thin (the desert):** spells come out a step smaller and dimmer, their edge colour broken by gaps.

### Magic in the world

- **Shard weapons:** the shard glows; each strike leaves a short trail of its element (fire sparks, frost glitter) along the blade's path.
- **Magical guns:** the muzzle flash takes the shard's colour; the shot leaves a coloured streak.
- **Wards:** a ward shows as a thin dome or plane of Ward shimmer #D8E2FF that becomes visible only where struck, rippling outward from the blow.
- **Enchanted items:** a faint pulse of their shard's glow once every 4 s.

### The Darkness's powers

| Power | What players see |
| --- | --- |
| Any power at all | The light everywhere in the realm dims one step for one second |
| The laws | A ring of black-and-gold law-runes, 2 m tall, burns into the ground around the region's edge |
| Eradication | The sky over the settlement turns to rolling black cloud; after 10 minutes the buildings crack, sag and collapse into ruin over the hour, from the edges inward |
| Curses and blessings | A tint over the land: a grey wash for a curse (one step of grey dither), a gold wash for a blessing |
| Reshaping | The ground ripples and flows like slow water, rising or sinking in the stepped terraces |
| Weather | A storm that comes from nowhere: clouds form in place over the target, not blowing in |
| Darkness | Lights go out one by one; shadows move against the sun and gather into walls or hands of solid black (#0A0A0A) with grey edges |
| Corruption | Black creeps outward from a point, dithered at its edge, over real days; plants grey and die behind it |
| Transmutation | The changed thing glows black and gold, then is its new matter |

## Below and beyond

### The caves

Caves are carved from the rock as tunnels 3 to 8 m wide and chambers up to 60 m across, their walls broken into the same terraced steps as the land, so they read as pixel-art rock. Darkness is real: without a light nothing is seen beyond 2 m (the Duskbound see a little farther), and a torch lights a ring of 8 m in four steps.

| Depth | How deep | How it looks |
| --- | --- | --- |
| Shallows | To 50 m | Rock of the land above, roots hanging from the roof near the surface, daylight at the mouths, water dripping, bats; ore as specks in the walls |
| Deep | 50 to 150 m | Rock darkens a step; chambers widen; stalactites and stalagmites; underground rivers and still pools that mirror the roof; ore in visible veins; glowing fungi (a few green-blue points) the only natural light |
| Abyss | Below 150 m | Huge black chambers whose far walls are never seen; cold air moving; shard veins glowing faintly in their Heart's colour; the rock begins to turn glassy at its deepest |

Each land's caves take its rock: red-black basalt and lava falls in the demonic; white stone and pale echoing halls in the heavenly; sea caves flooded by the tide in the water; blue ice caverns with frozen falls in the frost; root-choked, dripping, glowing caves in the jungle; dry sandstone with carved Forgotten niches in the desert; mossy limestone with underground streams in the forest; black slate with bones and silent pools in the dark.

### Mines

Players' mines are cut square (tunnels 2 m wide, 2.5 m high), shored with timber props and crossbeams every 2 m, lit by lamps on hooks, with rails for carts. An old mine's props sag and rot.

### Tombs of the Forgotten

The Forgotten built in pale grey stone (#B8B2A6) in a style no living people uses: tall narrow arches with a pointed keystone, walls carved with long bands of runes, statues of robed figures with smooth blank faces, ceilings painted with stars in gold that have faded. A tomb's door is a round stone slab with a seal rune at its centre. Inside: halls in a line, each lower than the last, lit by nothing until a warden's lantern wakes; sarcophagi of stone with blank-faced lids; rune tablets in niches (small grey slabs with lit carving). A great tomb has a sanctum: a round room with a domed roof, the keeper seated on a stone chair facing the door.

### Ruins of the Forgotten

The same grey stone and blank-faced statues, broken and overgrown in the land's own way. The kinds the Gazetteer names, as they look:

| Ruin | Look |
| --- | --- |
| Dry aqueduct (desert) | A line of tall arches marching across the sand, a stone channel on top, gaps where arches have fallen |
| Buried tower top, sand-filled temple, cliff tomb (desert) | Tower crowns and temple roofs sticking out of dunes; a temple facade carved into a canyon wall with a dark door |
| Broken bridge, ring of stones, mossy shrine, toppled watchtower (forest) | A stone arch ending mid-river; small standing-stone rings; a little roofed shrine green with moss; a tower lying in pieces in the trees |
| Burned keep, black obelisk, grave markers, roofless chapel (dark) | Blackened walls with empty windows; a 10 m obelisk of black stone with runes; rows of leaning grey markers; a chapel open to the dusk |
| Chained pillar, melted gate, slag-buried forge, cracked altar (demonic) | A pillar wound with huge black chains; a gate whose stone has run like wax; a forge half drowned in black slag; an altar split by heat |
| Stepped pyramid, vine-choked palace, carved head, sunken plaza (jungle) | A pyramid of nine steps under trees; colonnades lost in vines; a stone head 6 m tall with blank eyes; a paved square under brown water |
| Collapsed beacon, rune-stone, frozen longship (frost) | A fallen fire-tower on a headland; an upright carved stone; a ship's prow out of the ice |
| Observatory, colonnade, stair to nowhere, fallen statue (heavenly) | A ring of carved stone sighting-arms open to the sky; white columns along a cliff; a stair that climbs into air and stops; a 15 m statue lying on its face |

### The Old Ways

The Forgotten's roads: paved with large flat grey stones fitted tight, 4 m wide, edged with kerbstones, with a waystone (a squat pillar carved with a way rune) every kilometre. Worn but whole: grass between the stones. Broken: gaps, heaved slabs, fallen bridges. Mostly lost: only a line of kerbstones showing through the earth. A road a player clears and relays takes their people's paving.

### The Underneath

One vast lightless hollow below every abyss: floor, walls and roof of black glass (#0B0B0F) that reflects any light in long streaks; rivers of quicksilver (#C7CDD3), mirror-bright and slow; clusters of heartshards (white glints, #FFFFFF) grown from the glass like frost; utter stillness, no drip, no wind. At its centre, beneath The Darkness's tower, the foundations of the Forgotten's unfinished tower: a ring of grey-stone walls 30 m across, rising a few storeys and stopping, scaffold holes in their sides, as if the builders left that day.

### The Waste

Where a sunderstone pile has melted. Within it: ground grey-yellow and cracked, plants dead and bleached white, water standing in pools that shine a faint sick green-yellow at night, buildings scorched on one side. At its heart, the melted pile: a slagged mass of stone and fused metal, glowing dull red for months. Glowcrows (crows whose feathers shine green at night) and hairless ashhounds roam it. Its edge fades into the land around by a dither over a few hundred metres, and the whole Waste fades back to the land's own colours over its twenty real years.

## Beasts

Every beast of Creatures of the Realm, built to these numbers. Size is height at the shoulder (or length for long, low things). Beasts are drawn as real animals, low in polygons, with fur and feathers painted in chunky four-tone clumps; their eyes are one or two pixels with a highlight. All move by rules: a gait cycle tied to their speed, heads that turn towards sounds, tails and ears on springs. A tamed beast wears its owner's harness or collar.

| Beast | Size | Build and features | Colours | Motion and tells |
| --- | --- | --- | --- | --- |
| Red deer | 1.2 m; antlers 0.8 m | Slender, long-legged; stag's antlers of 8 to 14 tines (more tines on older stags) | Russet #8B4A2B, pale rump | Freezes, head up, then bounds away in high leaps |
| Wild boar | 0.9 m | Heavy front, short legs, a bristle mane, curved tusks | Black-brown #3A2A20, tusks bone white | Roots with its snout; charges head-down |
| Grey wolf | 0.8 m | Lean, long-legged, bushy tail | Grey #7D7A75 and tawny #A07850, yellow eyes | Lopes in packs; circles; howls at night with its head back |
| Brown bear | 1.4 m (2.5 standing) | Huge humped shoulders, dish face, small ears | Brown #5A3E2B | Shambles; rears up to threaten |
| Hare | 0.3 m | Long ears, long hind legs | Brown #8B6B4A; white #F5F8FA in Deepfrost | Hops, freezes, zigzags |
| Lanternmoth | Wingspan 0.3 m | A plump moth with feathered antennae | Brown-grey above; underwings glow pale gold #F2D27A | Flutters in slow loops at dusk; lights a 2 m circle; gathers at lamps |
| Thornback | 0.4 m, 0.9 long | Badger-shaped, armoured in overlapping bark plates, a ridge of thorns down its spine | Bark #5A3E2B, thorns pale #C9B48A | Waddles; curls into a ball when struck |
| Horse | 1.6 m | Many coats and builds: light (fast), heavy (strong), middle | Bay, black, grey, chestnut, dun, piebald | Walk, trot, canter, gallop as four gaits; tosses its head |
| Great cat | 0.8 m, 2 m long | Long, low, heavy-pawed | Spotted gold #D9A85B with black rosettes, or all black | Stalks low, still tail tip twitching; springs |
| River lizard | 3 m long | A swimming lizard, broad flat tail, low head | Green-black #1F3A2A | Lies like a log; surges from the water |
| Bright birds | 0.4 m | Parrots | Red #C2183C, blue #2E3A87, green #1F7A3A | Flocks wheel and screech between trees |
| Glasswing heron | 1.3 m tall | A tall heron; wings clear as glass, the bones showing through as thin lines | Pale grey body; wings see-through with a white edge | Stands still in shallows; wings flash light when it opens them |
| Mirebull | 1.3 m | A low, broad ox; a frill of moss along the neck; one broad flat horn across the brow | Swamp-grey #5E6A5A, moss green #5A7A3A | Wallows; lowers its horn to shove |
| Seal | 0.6 m, 1.6 long | Round, sleek | Grey #6C7A89 with dark spots | Hauls out on rocks; slips into the water |
| Shark | 2 to 4 m long | Torpedo body, tall fin | Grey #5B6A73, white belly | Fin cuts the surface in slow circles |
| Riding turtle | 1.5 m, 2.5 long | A sea turtle as big as a cart, mossy shell, saddle when tamed | Shell #5A6B3A with moss, skin grey-green | Slow paddling strokes; dives |
| Saltwing | Wingspan 1.2 m | A gull with a white crest crusted with salt crystals | White, grey wings, crest glittering | Glides over waves; cries |
| Bellshell | 0.8 m tall | A giant whelk the size of a barrel | Cream and rust-banded shell | Creeps; when struck, the shell rings (a visible ring of pixels) |
| Frost elk | 1.8 m; antlers 1.5 m wide | Great body, shovel-shaped antlers | White-grey #C8CED2 | Wades through deep snow, breath steaming |
| White bear | 1.5 m | Huge, long neck | White #F2F0EA, black nose | Swims between floes; stands to look |
| Sled dogs | 0.6 m | Thick-coated, wolf-like, curled tail | Grey and white, blue eyes | Run in pairs in harness; dig into snow to sleep |
| Rimehare | 0.35 m | A white hare whose coat is frost crystals | White with blue-white glints | Glitters as it runs; tinkles (shown by a sparkle every step) |
| Hornowl of the White Silence | 0.9 m tall; wingspan 2.2 m | Huge owl, ear tufts like horns | White and grey barred, amber eyes | Flies without any sound or wing-blur; turns its head fully round |
| Camel | 2 m at the hump | Tall, one-humped, long-lashed | Sand #C9A06B | Rolling pace; kneels to be loaded |
| Sand fox | 0.3 m | Small, huge ears | Pale #E3C88E | Darts between dunes; ears swivel |
| Scorpion | 0.2 m long | As long as a hand | Amber #C98A2B | Tail arched; scuttles |
| Vulture | Wingspan 2.5 m | Bald head, broad wings | Dark brown, pink-grey head | Circles high on the heat; hops on the ground |
| Dune strider | 3.5 m tall | A flightless bird twice a man's height, long legs, a crest of black plumes | Sand-coloured #D9A85B, black crest | Long fast strides that kick up sand |
| Glass beetle | 0.15 m | A beetle with a shell of fused green glass | Green glass #6FA88A, see-through | Its shell glints in the sun |
| Ash lizard | 0.7 m long | Arm-long lizard | Grey #6D6863 flecked with ember orange | Basks on hot rocks; flicks its tongue |
| Fire beetle | 0.1 m | Fist-sized | Shell glowing like a coal (#F26B1D) | Lights a 1 m circle; crawls in lines |
| Cinder bull | 1.7 m | A massive black bull | Black hide #1A1214 cracking to show red heat #F26B1D | The cracks pulse brighter when it is angry; snorts smoke |
| Slagmole | 0.5 m, 1 long | A blind, bristled mole the size of a dog, nose of hard black horn | Black-brown bristles, black horn | Burrows (a moving mound of earth); surfaces with a spray of grit |
| Pyre-moth | Wingspan 0.4 m | A moth with smouldering wings | Charcoal wings with glowing edges | Leaves a trail of sparks that fade |
| Mountain goat | 0.9 m | Stocky, beard, black horns | White #F2F0EA | Leaps between ledges |
| Great eagle | Wingspan 3 m | Huge eagle | Brown-gold #8B6B3A | Soars in wide circles; stoops |
| Sky ray | Span 6 m | A pale gliding manta | Pale #E2DED3 above, white below | Ripples its wing edges; glides in long arcs; saddled when tamed |
| Cloudgrazer | 1 m | A woolly six-legged beast like a sheep crossed with mist, its wool fading into wisps | White #F4F4F4, wisps dithered | Bounds so lightly it floats between steps |
| Bellcrane | 1.5 m tall | A tall white crane | White, a red crown | Its call shows as rings of pale pixels; dances in pairs |
| Bat | Wingspan 0.3 m | Small, leather-winged | Dark brown | Flits in jagged paths at dusk, many together |
| Raven | 0.6 m | Glossy and clever | Black with violet sheen | Hops, tilts its head, croaks |
| Grave hound | 0.8 m | A gaunt black hound, ribs showing | Black #141217, eyes pale | Silent: never barks; follows at a distance |
| Ashwillow | 6 m tall | A dead-looking willow, grey bark, hanging grey twigs | Dead wood #3A3530 | By day perfectly still; at night it shuffles a few metres on its roots |
| Duskmoth | Wingspan 0.6 m | Huge grey moth | Grey with a pair of painted eyes on its wings (pale, staring) | Rests with wings open on dead trees, the eyes watching |

The beasts of the deep sea, high air and the Waste follow in the next section with the monsters.

## Monsters, the creatures of sea and sky, the Lords and the wardens

**How monsters differ from beasts on screen.** Monsters are wrong: their motion is jerky or too smooth, their silhouettes break animal rules, and they carry a faint light of their own (eyes, cracks, cores). **By depth:** a deep monster is a quarter larger and one tone darker; an abyss monster half again larger, darker still, its eyes or core two steps brighter. **Dying:** a monster falls apart into what it was made of (ash, ice, rot, stone, water) over one second, leaving its remains as a small glinting heap. **Weak spots** are visible: a lantern, a core, a rune plate.

### Monsters of the caves

| Monster | Size | Shape | Colours | Motion and tells |
| --- | --- | --- | --- | --- |
| Cinder imp | 0.5 m | Knee-high, hunched, cracked coal skin | Coal black, cracks #F26B1D, eyes spark-yellow | Swarms; leaps; hisses into steam at water |
| Flame-hound | 0.9 m | A hound of black iron plates with fire between them | Black iron, fire #FF9F1C | Fire flares at each stride; sniffs the air for heat |
| Magma leech | 3 m long, arm-thick | A glowing worm | Lava orange #FF9F1C, darker rings | Lies in lava, rears and lashes |
| Clinker knight | 2 m | A man-shaped heap of slag, a burning heart behind its ribs | Grey-black slag, heart #F26B1D | Clanks slowly; the heart brightens before it strikes |
| Fallen sentinel | 2.4 m; wings 4 m | A winged guardian of white stone, face worn smooth, one wing broken | Pale stone #E8E4DA, cracks grey | Moves in stiff jumps between poses, like a statue that should not move |
| Hollow choir | Seven masks, each 0.4 m | Floating masks of white stone with open mouths | White stone, dark mouths | Drift in a ring; sing (rings of pale pixels from the mouths) |
| Glare-wisp | 0.2 m | A point of white light | White #FFFFFF with a pale halo | Drifts, pulses, flares blinding |
| The drowned | 1.8 m | Bloated grey-green dead, weed for hair | #3E5C5A, weed #2F4A22 | Lurch from the water, water pouring from their mouths |
| Blind cave eel | 3 m long | A white eel with no eyes | Pale white-pink | Swims in slow S-curves; strikes fast |
| Brine witch | 1.5 m | Crab-like body of coral and bone, a woman's face of shell | Coral #E07A5F, bone white, shell face | Scuttles sideways; the face never moves |
| Undertow | 3 m | A shape of darker water within water | Deep sea #0B2E4A, edges of foam | Seen only as a shadow moving against the current |
| Rime wraith | 2 m | A ragged shape of drifting ice motes around a cold blue light | Motes #D6EBF5, core #4A90E2 | Drifts towards warmth; frost spreads where it passes |
| Ice crawler | 0.6 m, 1.5 long | Many-legged, white | White #E8EEF2 | Clings to ceilings; drops |
| Frostwidow | 1.2 m, legs 4 m across | A great spider of blue ice | Ice blue #BFE3F2, see-through | Its web is frost on the walls, glittering |
| Mammoth's ghost | 4.5 m | A woolly mammoth half ice, half mist | Ice and dithered mist | Its legs fade into mist; tusks solid ice |
| Vine stalker | 3 m long | A hanging tangle of vines that becomes a body with a thorn-mouth | Vine green #2F5D34, thorns pale | Perfectly still, then uncoils in one movement |
| Venom spider | 0.6 m, legs 1.5 m | Shield-sized spider | Black and yellow #E9B824 bands | Jerky darts; rears to show fangs |
| Rotbloom | 1.2 m across | A pale flower the size of a cartwheel | Pale #D8D0C0, rotting brown centre | Breathes out clouds of spores (yellow-grey dither) |
| Temple ape | 2 m | A huge white ape with a carved stone mask grown into its face | White fur, grey stone mask | Knuckle-walks; beats the ground |
| Sand burrower | 4 m long | Segmented worm, ring of teeth | Sand #C9A06B, teeth white | A moving ripple under the sand, then bursts up |
| Dried husk | 1.8 m | A mummified traveller wrapped in sand-stiff cloth with old gear | Dry brown cloth, grey skin | Shambles; sand trickles from it |
| Mirage | As its viewer | Looks like whoever looks at it: drawn as the viewing player's own model, shimmering | Its viewer's colours, edges wavering | Copies the viewer's movements a moment late |
| Salt hydra | 3 m, five necks | A many-headed serpent of crusted salt | Salt white #F2F0EA, grey cracks | Heads strike in turn; a cut neck crusts over |
| Hollow wolf | 0.9 m | A wolf of bark and bone with an empty ribcage | Bark #5A3E2B, bone #D9CBB5, eyes green fire #3FA34D | Moves silently; green light seen through its ribs |
| Rot-tree | 5 m | A dead oak walking on its roots | Dead wood, grey moss | Creaks; roots lift and plant like feet |
| Mossmaw | 3 m across | A pool of moss that is a mouth | Moss green #5A7A3A | Flat until stepped on, then folds upward |
| Lantern-eater | 3 m long, thin | Shadow and twigs, many thin limbs | Near black, twig brown | Crawls on ceilings towards lights; lights near it gutter |
| Shade | 1.8 m | A darker shape in the dark, roughly a person, no face | #1C1E24, dithered edges | Glides; lights go out as it passes |
| Carrion knight | 2 m | A knight in rusted plate filled with crows | Rust #8B4513, black crows | Crows burst from gaps in the armour when it is struck |
| Whisperer | None | Unseen | None | A faint ripple in the air when it speaks; subtitles show its words |
| Bone choir | 3 m | A heap of skulls that rises into a shape of many arms | Bone #D9CBB5 | Skulls clatter and re-form; jaws move together |

### The deep sea, the high air, the Underneath and the Waste

| Creature | Size | Shape | Colours | Motion and tells |
| --- | --- | --- | --- | --- |
| Whale | 20 m | Vast, barnacled | Grey #4F5A63, barnacles white | Rolls at the surface; spouts; breaches rarely |
| Lanternfish shoal | 0.1 m each | Tiny fish | Blue glow #4FD1C5 at night | A cloud that follows ships after dark |
| Kraken-spawn | 5 m with arms | A grey squid | Grey #6C7A89 | Arms over the gunwale; clouds of black ink |
| The Leviathan | 80 m | A sea giant armoured in black scales, an eye like a ship's lantern | Black scales, eye pale gold | A ridge of scales breaking the surface; the eye opening |
| Maw-singer | 1.8 m | A pale eyeless thing like a drowned woman | Pale grey-white | Seen only at the Maw, half out of the water, singing |
| Stormkite | Span 2 m, ribbon tail 6 m | A narrow ribbon-tailed flier | Storm grey with pale ribbon | Rides the front of storms; dives |
| Isle-turtle | 60 to 200 m | A turtle carrying a sky isle | Shell under grass; skin grey | Drifts; its head turns slowly |
| Gale-harpy | 1.5 m; wings 3 m | A bird-thing of white feathers and stone talons | White, grey stone talons | Flocks; dives from above |
| Glass stalker | 3 m, thin | A tall thin figure of black glass | #0B0B0F, reflecting streaks | Invisible against the walls until it moves |
| Quicksilver serpent | 6 m | A serpent of living quicksilver | Mirror #C7CDD3 | Flows like liquid, splits and rejoins |
| The Nameless | 1.8 m | Grey figures with blank faces in Forgotten robes | Grey robes, no face | Wander near the tower foundations; stop and turn towards the living |
| Heartshard golem | 4 m | A hulk of black stone with heartshards grown through it | Black, heartshards white | Slow, earth-shaking steps; shards flare when it strikes |
| Ashhound | 0.8 m | A hairless grey wolf with too many teeth | Grey #8C8C8C | Runs in packs over the Waste |
| Glowcrow | 0.5 m | A crow | Black; feathers shine sick green at night | Watches from dead trees |
| The Melted | 2 m | A shape of slagged stone and fused metal | Slag grey, dull red glow inside | Walks where a pile once stood; the ground discolours under it |

### The Lords of the Abyss

| Lord | Size | How it looks | Colours | Motion and light |
| --- | --- | --- | --- | --- |
| The Cinder King | 8 m tall | A giant of cooling black rock cracked with fire, a crown of obsidian spikes | #2A1A14, fire #FF7A1A | Each step cracks the floor into lava; the cracks in it brighten as it is hurt |
| The Fallen Seraph | 6 m; wingspan 14 m | A winged sentinel of white stone, six wings (three broken), a blank golden face | #E8E4DA, face light #FFF6CC | Hangs in the air; its face flares blinding light |
| The Deep Mother | 40 m long | An eel-serpent coiled in a drowned cavern, crown of pale feelers | #0F2E3A, glow #4FD1C5 | Coils move through the water; feelers glow and sway |
| The Rime Wyrm | 30 m long | A serpent of living blue ice, frost-mist for breath | #BFE3F2 | Coils around pillars; breath freezes the air in a white cone |
| The Bloom | Fills its cavern (80 m) | A monster-plant: red flowers, grey vines, a heart-bulb deep inside | Flowers #C2183C, vines #2E6B2F | Vines reach; flowers open and puff poison |
| The Sandmaw | 30 m long, jaws 10 m | A burrower the size of a ship with three jaws that open like a flower | #B9783C | The sand sinks in a funnel before it rises |
| The Hollow Stag | 6 m at the shoulder | A giant deer of bark and bone, antlers of living wood, eyes of green fire | Bark #5A3E2B, bone #D9CBB5, eyes green | Leaves grow and die on its antlers as it moves |
| The Grave Herald | 3 m mounted | A knight of shadow on a horse of smoke, carrying a black banner | #0F0D12, light #6FCFB8 | The horse's hooves never touch the ground; the banner moves with no wind |

### The wardens of the Forgotten

| Warden | Size | How it looks | Motion and tells |
| --- | --- | --- | --- |
| Door warden | 1.4 m | A squat figure of grey stone (#8A8170) with a lantern for a head, its light rune gold #E9C46A | Stands still until the seal is touched; the lantern brightens as it wakes |
| Hall warden | 2.4 m | Tall, slender grey stone, four arms, a different blade in each; a rune plate glowing on its back | Turns at the waist; strikes in rhythm |
| Sanctum keeper | 2.2 m seated, 3 m standing | Robed and hooded stone figure on a stone chair | Rises slowly; its hood turns towards sounds |
| Swarm of keys | A cloud 3 m across | Hundreds of small bronze keys (#A97142) | Flies together like starlings, glinting |

## Weapons, shields and staves

### Swords

The Sword Forge (approved by the user) is the reference: each of the 107 patterns in The Swords of the Realm carries its own shape numbers (length, width, taper, curve, edge, tip, guard, grip, pommel), and a blade is built from them, then dressed by its people, metal, grade and shard. Every other bladed and hafted weapon follows the same layering.

**Metal.**

| Metal | How the blade looks |
| --- | --- |
| Iron (steel) | Grey #5B5E63 in four steps, a bright edge line one pixel wide; rusts at the ricasso and guard first when neglected |
| Silver | Bright #C0C0C8, a cooler highlight; tarnish creeps in as darker patches |
| Silvered iron | Iron body with a silver inlay line running down the fuller and a silver edge pixel; reads as two metals |
| Bronze | Warm #A97142; never rusts, greens at the hilt |
| Starsteel | Blue-silver #8FA6C8 with a glint #E6F0FF travelling slowly down the edge at all times |
| Wood or blunt (training) | Pale wood or a dull, edgeless grey |

**Each people's make** (from the Sword Forge):

| Make | Grip | Guard and pommel fittings | Look |
| --- | --- | --- | --- |
| Unkindled | Leather browns #4A2F1E to #C08A60 | Iron | Plain, practical, numbered |
| Rootkin | Green-wrapped #2F4A22 to #8FB574 | Bronze, leaf shapes | Grown curves, leaf-shaped pommels |
| Firebrands | Black #0E0A0B to #5A4446 | Black iron with ember-red accents #E4572E | Heavy, angular, flame-tongue quillons |
| Tidefolk | Teal #0F4A47 to #62BAB5 | Bronze with white shell #F4F1EA | Rounded, wave-curled guards |
| Rimeborn | Fur-brown #4A3828 to #BBA084 | Iron with ice-blue #9CC9E8 | Broad, knotwork on the guard |
| Skyborn | White #F5F3EE | Silver with sky blue #A8D8F0 | Slender, upswept guards, sun-disc pommels |
| Duskbound | Black #08070A to #3D3946 | Black iron with lamp-gold #D9A441 | Narrow, raven-beak pommels, runes on the guard |
| The Rebuilt | Iron grey #2B2E33 to #8A8E94 | Copper | Riveted, with a cable-wrapped grip |

**Grade** follows the rules of the look (crude to perfect). **A shard** sits in the pommel as a 3 × 3 pixel stone in its Heart's colour; small runes cut around it glow in its colour; when struck with, the blade trails its element.

### Other weapons of the hand

| Weapon | Size | How it looks |
| --- | --- | --- |
| Dagger | 0.25 to 0.4 m blade | A short blade, often a narrower copy of its people's sword; carried at the belt or in a boot |
| Axe | 0.7 to 1.2 m haft | A wooden haft (ash or oak) with an iron head; bearded, crescent or double heads by pattern; leather-wrapped grip |
| Spear | 2 to 3 m | A straight ash shaft with a leaf-shaped or square-sectioned head and a socket; a cross-bar on boar spears; a butt-spike |
| Hammer and mace | 0.6 to 1 m | A flanged mace head (six flanges) or a war hammer with a beak; iron haft or wood with iron langets |
| Great sword | 1.4 to 1.8 m | As swords, carried across the back |
| Bow | 1.2 to 1.9 m | Self bows of one wood (yew, elm), composite bows of horn and sinew curving back at the tips; the string a one-pixel line that pulls back to a V |
| Crossbow | 0.8 m | A wooden tiller with a steel or horn bow across its front, a stirrup, a trigger lever; a winding cranequin on heavy ones |
| Arrows and bolts | 0.75 m; 0.35 m | Wooden shafts, three fletchings in the people's colour, iron (grey) or silver (bright) heads; fire arrows have a wrapped head that burns orange |

### Shields

Round shields (0.8 m), kite shields (1.2 m), heaters (0.75 m), bucklers (0.3 m) and tower shields (1.5 m), from The Armour of the Realm. Wood faced with leather or plain, rimmed in iron (against players) or silver (against monsters); the face carries the owner's or town's device, painted in the pixel painter. Wear shows as splits and arrow holes; an axe's blow leaves a visible notch.

### Staves

| Part | How it looks |
| --- | --- |
| Shaft | Living wood, never sawn: a straight branch with its knots and a little of its bark, 1.2 m (short, 3 runes) or 1.8 m (long, 5 runes). Forest staves are oak-brown, jungle staves dark red-brown and glossy. A living staff puts out a leaf or two in spring and never fully loses them |
| Rune bands | Each carved rune a band 4 cm wide around the shaft, the rune cut into it, glowing in the wielder's element when used |
| Head | A setting of gold (#D4AF37: against players) or silver (#C0C0C8: against monsters) wrapped around the top of the shaft like roots gripping a stone, in the people's style |
| Shard | Held in the head's setting, glowing in its colour |
| Age | An old staff's wood darkens and polishes where the hand holds it, and its rune bands cut deeper (one more pixel of shadow) |

**Jewellery** is drawn small but clear: rings 1 pixel wide with a 1 to 2 pixel stone, amulets 3 × 3 on a chain line, circlets as a band of gold or silver; a set shard glows. Signet rings carry their owner's Mark.

## Armour

Each of the 94 armours in The Armour of the Realm is built as its real historical piece (its Earth source is named there), low in polygons, worn over the body and clothes. On top of that shape, its class, metal, people and state set its look.

### By class

| Class | How it looks | How it moves and sounds on screen |
| --- | --- | --- |
| Cloth and padding | Quilted cloth in vertical channels (stitch lines every 2 pixels), thick at the chest | Moves like heavy cloth |
| Paper and silk | Layered pale panels, lacquered edges | Light, stiff |
| Leather | Hardened leather panels, brown, stitched seams and buckles, darker where boiled and waxed | Creaks (no visible effect) |
| Hide, horn, bone and wood | Rawhide, plates of horn or bone, wooden slats laced in rows | Plates knock together |
| Scale and lamellar | Rows of small overlapping plates (each plate 2 × 3 pixels) laced with cord in the people's colour | The rows ripple as the body bends |
| Brigandine and laminar | Cloth outside with rivet heads in neat rows (one pixel each), the plates inside; laminar as horizontal bands | Quiet |
| Mail | A fine ring pattern (a 2 × 2 pixel repeating ring texture) in its metal, hanging loosely, darker in folds | Sways and clinks: highlights flicker as it moves |
| Mail and plate | Mail under plates at the chest, shoulders and limbs | Mixed |
| Plate | Smooth shaped plates, a sharp highlight running along every ridge, rivets at joints, articulated lames at elbows and knees | Plates slide over each other at joints |
| Bronze plate | As plate, warm bronze, often with muscles or patterns embossed | Greens at the edges with age, never rusts |

### By metal (the Codex's laws)

Iron armour guards against players and reads dark grey; silver armour guards against monsters and reads bright and cool; silvered armour shows silver edging on iron plates. Lead lining never shows outside, but leaded armour has a grey lead seal stamped on its breast. No armour is ever copper or brass.

### By people

The same rule as for blades and stations: fittings, trim colour and ornament follow the maker's people (black iron and ember for Firebrands, bronze and shell for Tidefolk, fur trim and knotwork for Rimeborn, bark and leaf for Rootkin, silver and gilt with sun motifs for Skyborn, black and silver with raven feathers for Duskbound, plain bolted iron for the Unkindled, grey patches for the Ashen, copper and rivets for the Rebuilt). A helm's crest, plume or horns follow its people too.

### Traits that show

| Trait | How it shows |
| --- | --- |
| Closed visor | The face is hidden behind slots; the wearer's own screen edges darken |
| Dazzling | Polished plates flash a white highlight towards the sun, seen from far |
| Shot-proof | A small round dent on the breastplate where it was proofed |
| Ceremony | Gilt edges, engraving, a cloak or tabard of the town's colours |
| Underwater | A round bronze helmet with small windows, a hose or tank on the back |
| Insulated | Rubber-dark (#262626) gloves and boots |
| Leaded | A dull grey sheen and the lead seal |

### Wear

Armour shows battle: dents (a darker pixel cluster where struck), scratches, broken rings in mail, cut laces in lamellar, rust from the joints outward when unoiled. A piece at a tenth of its life hangs by one strap.

## Firearms and ammunition

Each of the 99 firearms in The Firearms of the Realm is modelled on its real Earth original (named there): its true length, barrel, stock and action, simplified to pixel art at 32 texels to the metre (a 1.4 m musket is about 45 pixels long). Then its ignition, tier and maker set its finish.

### The ignition you can see

| Ignition | What shows on the gun | Firing |
| --- | --- | --- |
| Touch-hole | A plain tube on a stock or pole, a hole near the back; the shooter holds a glowing match | A spurt from the touch-hole, then the shot |
| Matchlock | An S-shaped arm holding a smouldering cord (a glowing orange pixel at night, with a thread of smoke) | The arm dips into the pan: a puff, a pause, the shot |
| Wheellock | A round steel wheel-plate on the lock, a spanner hung at the belt | Sparks shower from the wheel |
| Flintlock | A hammer gripping a flint, a frizzen over the pan | Spark and pan-flash, then the shot |
| Percussion cap | A hammer over a nipple with a small copper cap | A sharp crack, no pan flash |
| Cartridge | A closed action: bolt, lever, slide or breech-block | Ejected cases (copper) spin out and lie glinting |
| Electric | Cables to a battery box; a signal-blue pilot light | A blue spark at the breech |
| No powder | A tank (air or steam) with a gauge, or a tube (rockets) | A hiss of vapour, or a flame-tailed rocket |

### Finish by tier

| Tier | Finish |
| --- | --- |
| Hand-forged | Visible hammer marks, a welded seam along the barrel, a stock carved by hand, bands of iron wire |
| Workshop | A true round barrel, a carved stock, fittings in bronze or iron, engraving on masterworks |
| Machined | Even, sharp edges, blued steel (Blued gun metal #2F3A44), walnut stocks (#5C3A21), a checkered grip (a 1-pixel crosshatch) |
| Factory | Plain, identical, a stamped serial number and maker's Mark, wood or dark furniture |
| Foundry | Great cast barrels of bronze (#A97142) or iron, with cast rings and a cast emblem; carriages of timber and iron |

### Makers and magic

Guns take their maker's people in their furniture (grip and stock wood, inlay, fittings), as blades do. A **magical gun** carries its shard in a setting on the barrel or lock, runes cut along the barrel that glow in its colour; its flash and trail are its element's colours.

### Firing on screen

- **Black powder:** a big white-grey smoke cloud (Marrowpowder smoke #E8E6E0, dithered) that hangs for 5 s and drifts with the wind; a flash two pixels long (Muzzle flash #FFE08A); in a battle of muskets, the field fogs.
- **Clearpowder (cartridges, machined and later):** a small flash, a thin wisp of smoke.
- **Shot in flight:** not drawn except tracers or magic; strikes show as a puff of the struck material (dust, splinters, sparks on metal) and a hole decal.
- **Recoil:** the body jolts back; braced guns knock an unbraced shooter a step.
- **Heat:** an overheated barrel glows dull red and shimmers.

### Ammunition

| Ammunition | How it looks |
| --- | --- |
| Ball and powder | A lead ball (grey dot) and a paper cartridge (pale twist of paper); powder horns and flasks |
| Shot | Small lead pellets in a bag |
| Copper cases | Copper cylinders with a dull grey tip (iron-cored, against players) or a bright silver tip (against monsters); clips and magazines in iron |
| Silver shot | Bright balls and tips that catch the light |
| Shells and rockets | Fat cylinders with a fuse or nose; painted bands showing what they carry |
| Cannon balls | Iron spheres in a stack (pyramid), bombs with fuses, grape in bags |

Brass never appears: where Earth used brass, the realm uses bronze or copper.

## Clothing

Clothes are real meshes worn over the body and its skin, in layers by the seven body places (Clothing of the Realm). Cloth is drawn by its weave and weight: a pattern in the texture (2 × 2 pixel repeat), how it folds (stiff or soft), and how it moves (by springs, with the wind). Dyed cloth takes the dye's colour (The Realm's Colours, Dyes) in four tones.

### How each cloth looks

| Cloth | Texture and colour undyed | How it hangs and moves |
| --- | --- | --- |
| Linen | Fine plain weave, Linen #E6DCC8 | Crisp, creases in sharp folds |
| Wool | Soft, slightly fuzzy edge pixels, Undyed wool #D8CFC0 | Heavy folds |
| Cotton | Smooth, pale | Light, quick to flutter |
| Hemp | Coarse visible weave, tan | Stiff |
| Leather | Smooth with a sheen line, Leather #7B5134, stitched edges | Stiff, creases at joints |
| Fur | Chunky clumps, Fur #7A5C43 or the beast's coat | Bulky; the edges stir in wind |
| Felt | Flat, matte, no weave | Thick and still |
| Cloudwool | White wisps at its edges that drift like mist | Floats: lifts in the slightest wind |
| Crystal fur | White with blue-white glints that sparkle as it moves | Bulky; tinkles (a sparkle every step) |
| Mirehide | Swamp-grey, smooth, always faintly wet-shining | Supple |
| Cinderhide | Black with faint red cracks | Stiff |
| Emberskin | Grey scales flecked with ember orange | Stiff, scaly |
| Barkplate | Bark plates (5 × 3 pixels) sewn over cloth | Plates overlap as it bends |
| Owlfeather | White-grey barred feathers | Soft, no flutter at all |
| Kelp-linen | Green-brown, a ribbed weave | Heavy when wet |
| Saltleather | Grey, salt-white at seams | Supple |
| Ribbonsail | Long pale ribbons woven, translucent | Fills and billows in the faintest wind |
| Jungle silk | Shimmering pale (#F3EEE4) with a moving sheen | Flows |
| Frost silk | Pale blue-white, cold sheen; a faint frost on its edges | Flows; never stiffens |
| Crawler silk | White, very fine | Light |
| Shade-silk | Black that drinks light: its lit tone is as dark as its shadow tone, only the edges show | Flows silently |
| Crow-cloth | Glossy black with a violet sheen, a feather texture | Sheds rain as rolling drops |
| Glowscale | Pale gold scales that glow softly in the dark (#F2D27A), lighting a 1 m circle | Shimmers |
| Glasswing | Clear, see-through with white feather lines | Catches light like glass |
| Witchweave | Coral-pink threads in a net pattern | Stiff, never frays |
| Emberweave | Wool with a faint red glow in its weave at night | As wool |
| Tideweave | Kelp-linen with a moving water-light ripple | As kelp-linen, but never heavy |
| Rimeweave | Crawler silk with blue frost glints | As silk |
| Rootweave | Hemp with tiny green threads that grow back into tears | As hemp |
| Skyweave | Cloudwool with a light-gold shimmer | Billows like a sail |
| Duskweave | Shade-silk with a violet sheen at its edges | As shade-silk |

**The realm's own fibres:** ash-flax cloth is grey and slightly glittering, as if dusted with ash; moonmoss felt is pale silver-green and faintly luminous in the dark; sunflax linen is warm cream with a gold sheen in sunlight; saltreed weave is a stiff pale basketwork; vine-bark cloth is a beaten red-brown sheet with a fibrous grain.

### Garments in the world

- **Cut follows place:** underlayers show only at collars and cuffs; garments define the silhouette (tunic, robe, coat, dress, kilt); outer layers (cloaks, mantles, oilskins) hang from the shoulders and swing; head, hands, feet and girdle are small pieces that read as accents.
- **Each named garment** in Clothing of the Realm is drawn from its cloth and its people's dress: the rime-mantle a white hooded cape of crystal fur; the dune robe long and loose with a head-cloth; the stoker's coat a long cinderhide coat with deep pockets; the oilskin a wax-shining yellow-brown coat; the shade-cloak a hooded cloak of shade-silk; the wind-robe long and slit to the hip; the glider cape wide, with batten ribs that spread like a bat's wing when opened; the barkplate coat plated like a pinecone; the leafwrap layered with real leaves; the smith's apron of emberskin with a bib; the pilgrim's cloak grey wool with a patch sewn on for each Heart visited, each patch in that Heart's colour; the crown-mantle long, furred and edged in gold; the grey cloak of welcome plain undyed grey; festival masks painted wood or paper in the festival's colours; the black-and-gold of the Darkening, black cloth with gold stitching.
- **Wear and dirt:** clothes fray at hems, fade one step in strong sun over weeks, stain at knees and cuffs; a soaked garment darkens one step and drips.

## Vehicles

### Earth's vehicles in the realm

Every vehicle in The Vehicles of the Realm that comes from Earth is built as its real original (named there): its true size, wheel count, hull shape and rig, simplified to pixel art. Then the realm changes it in four ways:

- **No brass:** fittings, boilers' trim and lamps are bronze or copper.
- **The maker's people:** paint, trim and figureheads follow the builder's people (black and ember for Firebrands, white and teal with shell for Tidefolk, and so on, as for stations). Ships carry a figurehead in the people's style; coaches and cars their people's colours.
- **The tradition's look** for powered vehicles: Steam (copper pipes, a tall chimney, white steam), Engine (rust, soot, flame and black exhaust), Wire and Electricity (black iron, cables, signal-blue lights, near silence), Sun (white stone and green growth, glass, sails).
- **Grade and wear** as for every made thing; a hull that has taken damage shows patched planks or riveted plates.

**Moving parts are always animated by rule:** wheels turn with speed, pistons and paddles keep time with the engine, sails fill with the wind's direction and strength, rotors and propellers blur into a disc of dithered pixels above a set speed, smoke and steam rise and drift with the wind.

### The realm's own craft

| Craft | Size | How it looks | In motion |
| --- | --- | --- | --- |
| **Sky skiff** | 5 m long, 1.8 m wide | A small open boat-hull of light wood, a keel of bronze with an air shard set in it glowing pale gold (#FFF8DC); a single mast with a triangular sail; rope rails | Hovers 1 to 30 m up; the shard's glow pulses with each lift; the sail fills; a few light motes fall from the keel |
| **Sand skiff** | 6 m long, 3 m wide | A wind sail on a narrow deck on three broad wooden runners | Skims over sand leaving a plume of dust and twin grooves |
| **Lava skimmer** | 7 m long | A heavy hull of black basalt with a fire core visible through an iron grille in its stern | The lava under it stays bright and molten in a wake; heat shimmer over the deck |
| **Water skimmer** | 4 m | A light, flat hull with a water core in a bronze housing at the stern | A jet of white water shoots out behind; it planes on its bow |
| **Root-boat** | 6 to 12 m | A hull grown, not built: living wood with the grain flowing along it, branches forming its ribs, a few leaves sprouting at the gunwale, roots trailing below the waterline | Leaves stir; a tear in its side slowly knits over (wood grows across it over real days) |
| **Cloud barge** | 10 m long, 4 m wide | A flat barge buoyed by bales of white cloudwool and a float-gas bag above, towed by sky rays on long traces | Floats 2 to 4 m over marsh and water; the rays' wings ripple; the bag sways |
| **Frost-runner** | 6 m long | A long sled of pale wood on bronze runners, a frost core under the runners glowing blue | Lays a strip of blue ice ahead of itself even over grass or water, which melts behind in an hour |
| **Ashwalker** | The cinder bull, 1.7 m, howdah 2 m high | A cinder bull with a howdah (a fighting box) of black iron strapped on its back, iron plates over its brow | The bull's red cracks pulse with its stride; the howdah sways |
| **Gale-glider** | Span 9 m | A glider of white harpy plumes laid like a bird's wing over a light frame, stormkite ribbons trailing from the wingtips | The ribbons stream; it banks like a bird, feathers flexing |
| **Deep bell** | 2 m tall, 1.8 m across | A bell of bronze (#A97142) with round windows, lit inside by a captured glare-wisp (a white point), a hose rising to the ship | Bubbles rise from its rim; its light falls in a circle on the sea floor |
| **The Fold gate** | 4 m tall pair | Two arches of grey Forgotten stone carved with way runes; when open, the space within them shows the other place, rippling at its edges | The runes light in moonlight #C9D6E8 one by one; the far place fades in |

### Mounts and harness

Riding beasts wear tack in their rider's people's style: saddles of leather, bridles with bronze or iron fittings, saddle-cloths in the people's colours. Sky rays wear a broad belly-strap and a saddle forward on their back; riding turtles a saddle bolted to a shell frame; camels and dune striders a high saddle with bags.

## Machines

Machines are built from visible parts (frames, wheels, gears, pistons, pipes, belts, cores), and every part a player fits shows. A working machine moves: gears mesh tooth by tooth (stepped, never blurred below speed), belts run, pistons slide, gauges' needles swing. Colours come from The Realm's Colours, Machine traditions.

### The four traditions

| Tradition | Materials | Signature look | When running |
| --- | --- | --- | --- |
| **Steam** | Copper #B87333, riveted iron, bronze trim | Round boilers with rivet rows, copper pipes with bends and valves, a tall chimney, pressure gauges with a red line | White steam (#E8E8E8) puffs in time with the pistons; the firebox glows Furnace #D9480F; a hiss and a whistle; a boiler pushed too hard shakes and its gauge needle trembles past red |
| **Sun** | White stone #F2F0E6, glass, living green, sailcloth | Glass panels and mirrors facing the sun, vines grown along frames, sails and windmills, water channels | Mirrors track the sun; green leaves grow on its frame and flower when it runs well; glints of light (#CFF1EF) |
| **Engine** | Rusted iron, soot, black pipes | Heavy blocky engines, exhaust stacks, fuel drums, chains | Black exhaust (#1C1A19) in coughing puffs, flame (#F28C28) from exhausts, oil stains spreading, a constant shake |
| **Wire** | Black iron #121314, copper wire, glass valves | Cabinets with cable runs, coils, valves glowing, small signal lamps | Valve glow #FF9E3D, signal glow #3FD0E0 lights blinking, a hum; sparks when a fault shows |

Where traditions meet, a machine shows both (a steam engine with signal lamps; a Sun mill with a copper gearbox).

### Electricity

- **Wires** hang between poles as one-pixel lines with a slight sag, on glass insulators; inside buildings they run along walls in neat lines.
- **Batteries** are glass jars (wet cells) in wooden racks, the liquid visible; later, black boxes with copper terminals.
- **Lights:** electric bulbs give Bulb light #FFE6A8, steady, no flicker (unlike fire); arc lamps and searchlights #F4F8FF, harsh and white with a visible beam in fog or dust.
- **Sparks and shocks:** bright jagged three-pixel arcs (#CDE7FF), a flash of the struck thing's outline.
- **Generators:** spinning drums of copper winding with brushes; water and wind generators at their wheels.

### Reckoners (thinking machines)

A reckoner is a wall of black iron cabinets with rows of valves behind small windows, banks of switches, and punched cards or tape feeding through. Its screen, where it has one, is a round glass glowing green (Glow screen #7CFFB2) with text in chunky 3 × 5 pixel letters. Running, its valves flicker and its relays click (rows of tiny lights changing). A small reckoner (later) is a single cabinet on a desk with a keyboard of round keys.

### The Ether (wireless)

Aerials are tall masts or wires strung between masts, sometimes with a ball at the top. Sending, a faint ring of signal-blue pixels pulses outward from the aerial (seen only by those with a receiver nearby). Receivers are wooden boxes with dials and a horn speaker; a valve set glows orange through its back.

### Sunderstone piles

A pile is a block of graphite bricks (Graphite #3C3D40, sheen #6A6C70, matte) the size of a small house (8 × 8 × 6 m), pierced by channels; silver control rods (#C0C0C8) rise from its top on chains; lead shielding (#4F5359) walls around it; the Deep rune Kindling carved on its face glows when the pile is woken. Awake, it is quiet: a deep red glow inside the channels, heat shimmer above, pipes carrying steam to engines. A runaway: the channels glow orange then white, the rune flickers, the graphite cracks, steam bursts; melted, it becomes the Waste's glowing slag heart. The taint meter is a box with a swinging needle and a window that glows a sick yellow-green as taint rises.

### The Rebuilt's implants

Arms, legs, eyes and spines of iron and copper, jointed like armour, with visible pistons or wire tendons, copper cable along them, a small signal-blue light at each powered joint. An implant eye is a round lens with a ring of copper and a red or blue point at its centre. Each carries its fitter's name engraved (a short line of 1-pixel letters).

## Settlements and homes

### Claims

- **Hearthstone:** a waist-high (1 m) carved stone, round or square by its maker's people, with a small round hollow at its top where the gold core sits glowing faint gold (#F6E27F). With a gem, the gem is set beside the core; with an onyx, the stone is banded black and white. A cold claim's core goes dark grey.
- **The claim's edge** is not drawn on the land. A player who holds a map or looks at a hearthstone sees it as a faint line of gold dashes for a few seconds.
- **Hearthfire (a hamlet's and up):** a stone fire-ring 3 m across in the settlement's heart, always burning (a living campfire that never needs fuel), the settlement's name carved on its rim once it is a village.

### Building pieces

Buildings are made of pieces on a 0.5 m and 1 m grid: walls, floors, roofs, stairs, doors, windows, pillars, beams and fences. Each piece comes in every building material, drawn at 32 texels to the metre:

| Material | How it looks |
| --- | --- |
| Wattle and thatch | Woven sticks daubed with mud; thatch as thick rows of straw-gold strands with a ragged edge |
| Timber | Planks with grain and nail-heads; log walls with round ends at corners; shingle roofs |
| Stone | Blocks in courses with mortar lines, a different shape per land's rock; slate or stone-tile roofs |
| Brick | Red-brown bricks in a bond pattern; clay tile roofs |
| Iron | Plates with rivet rows; corrugated roofs for the Rebuilt |
| Glass | Small panes in wooden or iron frames, reflecting the sky in a streak |

Each people builds its pieces in its own style (The Kindled and the nine peoples, above), so a street shows who built it.

### Decay of buildings

| Stage | How it shows |
| --- | --- |
| Worn | Colour faded one step, scuffs, moss starting in damp lands |
| Weathered | Cracks, loose shingles, stains under windows, rust on iron |
| Failing | Holes in roofs, sagging beams, broken panes, plants growing in walls |
| Ruin | The piece falls; rubble heaps that sink into the land over months |

On hallowed ground decay shows at half speed, and the ground there has a faint warmth: flowers, well-trodden paths, worn steps.

### Town works

- **Walls and gates:** wooden palisades of pointed logs, stone curtain walls with walkways and crenellations, towers at corners, gatehouses with portcullises (iron grilles that drop); banners on the gate.
- **Wells:** a round stone wall with a roof and a bucket on a windlass.
- **Markets:** stalls with striped awnings in the town's colours, goods laid out as real items, a market board (a wooden board with pinned notices and prices chalked).
- **Mints and banks:** stone buildings with iron doors and barred windows; a bank's ledger room with tall desks; a mint with the coin press visible through a grille.
- **Halls:** the largest building of a town, with its banner over the door and the hearthfire before it.
- **Taverns:** a hanging sign with a painted picture (by its owner, in the pixel painter), a hearth, a long bar with casks behind, tables and benches, candles in bottles; warm light spilling from the windows at night.
- **Wonders:** each wonder is built as its own great structure (the Codex's Wonders), always at least 30 m in its longest measure and visible from far; it carries its town's banner.

### Inside a home

- **Beds** (the hearth of a home): straw pallets, wooden beds with quilts, four-posters; a quilt in the owner's colours.
- **Mirrors** (where skins are changed): a polished silver or glass mirror in a frame, showing a true reflection.
- **Tables, chairs, chests, wardrobes, shelves, racks, rugs, lamps:** all made at the workbench, carpenter's style by people; chests show a lock plate; bookshelves show real books' spines in their bindings' colours; weapon racks show the real weapons.
- **Paintings** hang in frames, showing the painted canvas exactly as painted.
- **Light at night:** a lived-in home glows from its windows (candle and lamp colours); an empty one is dark.

## Everyday things

Every item has a model in the world (32 texels to the metre) and a 32 × 32 pixel icon drawn from the same model, three-quarter view, lit from the upper left, outlined one pixel. Items lying on the ground glint once every few seconds so they can be found.

### Tools

Pickaxes, axes, shovels, hammers, saws, sickles, scythes, fishing rods, nets, hoes: wooden hafts with iron (or bronze) heads in their real shapes; their people's grip colours; wear shown as chips and a shinier, darker grip where the hand goes. Lockpicks are a small roll of leather with thin wires. Spyglasses are tubes of leather and bronze.

### Light

| Light | Look | Light thrown |
| --- | --- | --- |
| Torch | A wooden stick with a pitch-wrapped head, flame two tones, sparks rising | Torch #FF9A3C, 8 m, flickering |
| Candle | Tallow or wax stick in a holder, a teardrop flame | Candle #FFC27A, 3 m |
| Oil lamp | Clay or bronze lamp, a small steady flame | Oil lamp #FFCF7A, 5 m |
| Lantern | A bronze or iron frame with glass or horn panes, a candle or wick inside, a ring to hang it | 6 m, steadier than a torch |
| Campfire | A ring of stones, crossed logs, flames, embers, smoke drifting with the wind | Campfire #FF8A2B, 10 m |
| Glowdust | A pinch of pale violet glitter in a glass vial | Glowdust #E9E4FF, 2 m, cold and still |
| Light bulb | Glass bulb on a cord | Bulb light #FFE6A8, 8 m, steady |
| Searchlight | A drum with a lens on a stand | #F4F8FF, a beam 300 m |
| Flare | A paper tube burning bright red | Flare #FF4040, 30 m, smoke trailing |

### Ropes, kits and small gear

Rope in coils (hemp tan, crawler silk white); medicine kits as leather rolls with bandages and pots; syringes of glass and bronze; waterskins and bottles; packs as leather and canvas bags whose bulk grows with their load.

### Coins and money

| Coin | Look |
| --- | --- |
| Gold mark (5 g) | A small gold coin, 18 mm across and 1 mm thick, the minting town's emblem on one face and its mint mark on the other; 2 pixels wide in hand, a stack glints |
| Silver mark (10 g) | A broad silver coin, 26 mm |
| Copper bit (20 g) | A large copper coin, 32 mm, often with a square hole in the middle (strung on cords) |
| Banknotes and ledgers | Notes printed on paper in a town's colours with its seal; ledgers as heavy bound books with columns |

Coins from different towns differ in their emblems; worn coins lose their faces' detail.

### Books, paper and maps

- **Books:** bound in leather, cloth or wood, in their binding's colour, with clasps; open, they show real pages of the player's own writing in a pixel hand. Scrolls are rolled with a ribbon and a seal.
- **Paper and parchment:** paper is white to cream, parchment (#E9DFC7) yellower with uneven edges. Ink is black (lampblack), brown (oak-gall) or coloured; rune ink glows faintly gold.
- **Maps:** drawn by players at the cartographer's table, held up to read: the land drawn in ink and colour, with the cartographer's own marks, a compass rose and their Mark. A map shows only what was surveyed.
- **The journal:** a small leather book with the player's name on its cover, its pages filling in the realm's words.

### Food and drink

Food is drawn as itself and shows its state: raw meat red, cooked brown with highlights, burnt black; bread golden-crusted; fruit bright; spoiling food grey-green with flies (a few moving dark pixels); dried and smoked food dark and shrunken. Drinks in clay mugs, horn cups, glass bottles: ale amber with foam, mead gold, wine red. Feasts on tables show every dish laid out.

### Games

Dice of bone with pips; Crowns and Shades cards (gold crowns on dark backs against grey shades), held fanned in the hand; the Tower board, a square board with a stepped tower in the middle and pieces of wood or stone in two colours; contest targets of straw with painted rings.

## Seasons, festivals, events and marks

### The year on the land

Seasons follow the real calendar in Bulgaria, and the land changes with them (the frost, heavenly, demonic and dark lands change least):

| Months | The land |
| --- | --- |
| Deepfrost, Thawing | Snow over the forest and the borders; bare trees; frozen rivers (cracking in Thawing, floes drifting); breath steams |
| Seedwake, Rainmoon | Fresh pale greens (the forest's grass one tone lighter), blossom on fruit trees, rivers high and brown, puddles |
| Bloom, Highsun | Full green, flowers in meadows (scattered colour pixels), long gold evenings, heat shimmer in the desert at its strongest |
| Embers, Harvest | Grass yellowing, fields of gold grain, dust on roads; the demonic lands glow brightest |
| Fallow, Ashfall | Leaves turning gold, red and brown, then falling (drifting leaf pixels in the wind); first frost white on grass at dawn |
| Longnight, The Darkening | Bare branches, long blue dusks, mist, early snow; lit windows everywhere |

**Day and night:** the sun's light warms at dawn and dusk (the lit tone shifts towards Morning gold) and cools at night (towards Moon #C9D6E8). Night is truly dark away from lights: the land falls to its two darkest tones and only lights, Hearts and eyes show colour. The moon's real phase is drawn in the sky; at full moon the land is lit in silver-blue; at new moon it is black.

### The sky

The sky is a dome painted in pixel art: the land's sky colour, dithered bands near the horizon, chunky clouds that drift with the wind. At night, the realm's stars in their true constellations (the twelve of the Codex's lore), and the seven lights (Hearth, Lantern, Ember, Messenger, Crown, Lamp of Evening, Slow One) as larger single points in their own colours moving on their paths. The Darkness's tower stands above the Threshold in every view of the sky.

### Festivals

| Festival | How the realm looks |
| --- | --- |
| The Darkening's Eve | Black and gold everywhere (#0A0A0A, #DBA83D): black-and-gold cloth hung on doors, every hearth and window lit all night against the longest dark, lanterns carried in lines |
| Highsun | White and gold (#FFFDF5, #F6D58E): white banners, flower garlands, Sun machines decked in green, bonfires at sunset |
| The equinoxes | Grey balance (#9A9A9A): grey and white ribbons, scales hung at markets |
| Founding Day | Every town's banners out; fireworks from powder benches (bursts of pixels in every colour) |
| Each people's own festivals | In their colours, as in The Peoples and Their Ways (flowers in Rootkin hair, shell lanterns of the Tidefolk, and so on) |

### Events

| Event | How it looks |
| --- | --- |
| Skyfall | The warning star: one bright extra point (#E6F0FF) for a night. Then a streak of white fire across the sky and a flash; at the crater, glowing rock (Crater glow #FF7A1A) fading over a day, a black-silver starsteel lump at the centre, smoke rising |
| Abyss surge | The ground's tones dim a step in that land; cave mouths breathe dark mist; animals running from caves; at night, monster eyes everywhere |
| Grey plague | The sick cough (a small grey puff), skin a step greyer; quarantine marked by grey cloth on doors |
| Heart flare | The Heart brightens two steps; its motes thicken across its whole land; a column of its glow rises into the sky, seen from anywhere |
| Leviathan rising | The sea goes glassy calm and darker; wreckage floats |
| Locust year | Clouds of brown pixels moving over fields; crops stripped to stalks |
| Great storm | The sky blackens across several lands; rain in heavy streaks, trees bent at wind 4, lightning every few seconds |
| Eclipse | The sun or moon darkens on its real path; every Heart dims (Dimmed Heart #3A3A3A) |
| The Darkness's trial | His voice in every ear; the light dims a step for a second everywhere; his words shown as a gold subtitle while he speaks |

### Marks of law and rank

Outlaw shadow, grave-robber grey and the grey brand are set under The Kindled (above). Titles (the Wayfarer, rulers' titles) show as a small gold mark (Title gold #C9A227) beside a player's name when looked at closely; a crown-mantle or a ceremony piece shows rank in the world. Bounties show on market boards as painted notices with the player's likeness (painted by whoever posts it).

## Physics you can see

Every rule in The Physics of the Realm shows on screen, drawn by the rules of the look (four light steps, dither, 12 frames a second for effects).

| What happens | How it looks |
| --- | --- |
| Falling and landing | Dust puffs in the ground's colour on landing (a ring of 6 to 10 pixels); a hard landing jolts the camera by 2 pixels; a broken leg shows as a limp |
| Stagger and knock-down | The body is thrown back along the blow and rocks; knocked down, it lies for 1.5 s, then rises |
| Sliding on ice | The feet keep their pose while the body slides; a thin line of scratched white pixels behind |
| Stress in a building | At 70%: dust sifting in thin streams from joints; at 90%: cracks drawn as dark jagged lines across the piece, which visibly sags by 1 to 3 pixels |
| Collapse | Pieces break along their cracks into chunks that fall with real weight, tumbling, and raise a cloud of dust in the material's colour that settles over 5 s |
| Water flowing | Moving water shows a band of lighter pixels running with the flow; falls are stepped foam; a filling hollow rises in clear steps of depth |
| Pressure and depth | The view tints green-blue, darkening a step every 10 m; bubbles rise from divers |
| Ice | Clear blue (#BFE3F2) with white bubbles; thin ice is darker and shows the water through it; cracks spread as bright lines (#E8F6FF) with a sound before it breaks |
| Floating and sinking | Floating things bob with the waves; sinking things send up bubbles and fade into the depth tint |
| Lava and its crust | Bright lava (#FF9F1C) under drifting black crust plates (Lava crust #2A1C17) that crack to show the glow; quenched by water, it hisses into obsidian (#1A1820) under a white steam burst |
| Heat haze | Air over fires, lava, forges and hot sand waves in a dithered shimmer |
| Metal glowing | A heated piece passes through the incandescence steps: dull red #7A1E12, cherry #B3261E, orange #E8641E, yellow #F5B43C, white heat #FFF1C9 |
| Fire | Tongues in three tones of its colour; spreading flame creeps along wood as a moving front; charred wood turns black with ember cracks; smoke rises and gathers under ceilings as a dithered grey layer |
| Wind | Grass, cloth, hair, smoke, banners and rain all lean one way; gusts ripple across grass as a moving lighter band |
| Projectiles | Arrows and bolts drawn in flight with their arc; bullets unseen but for tracer or magic; a strike throws chips of the struck material; a ricochet throws a spark and a whine |
| Lightning | A three-pixel jagged bolt (#F4F8FF, edge #CDE7FF) to the highest point; the whole scene flashes one step brighter for two frames; a lightning rod glows briefly at its tip |
| Sound you can see | Bells, horns and resonance show nothing in the world except the shattering they cause; a deaf-setting option draws a ring of Note ring #F2EBD8 pixels at the source |
| Gases | Smoke and steam as moving dither; firedamp and blackdamp invisible (a canary falls silent, a Wire sensor's lamp blinks); float-gas burns in one bright pale sheet (#FFF4C2) |
| Ash Sea | Its grey surface rolls slowly; a standing figure sinks visibly a step at a time |

## The new mechanics

### The Veins of flow

- **Unseen by the eye.** Nothing on the land shows a Vein, except through the ways of finding them.
- **The Sight rune** draws a Vein as a thread of the caster's element colour, 1 pixel wide, running through the ground and terrain at its depth (drawn through solid ground as a dashed line), for a minute. A node shows as a slowly turning knot where two threads cross.
- **A vein-rod:** two thin gold wires (#D4AF37) bent in an L, held in both hands; they swing towards each other over a Vein and spin over a node.
- **A vein-tap:** a gold stake 1.5 m tall, 5 cm thick, with a machine rune and a Way rune cut in it glowing faintly in signal blue and moonlight; a gold conduit runs from its head along the ground to its machine. Drawing hard, its runes brighten; overdrawn, it cracks with a burst of every element's colour at once (seven colours in one ring, 5 m across).
- **Dry ground:** the grass a step greyer, crops thinner, a faint dullness to the land's colours.
- **Old waystones** stand only on Veins: squat grey pillars carved with way runes.

### Resonance

- **A tuning fork:** bronze (#A97142), 15 cm, two tines; struck, the tines blur (two pixels wide) for 2 s.
- **A shard-fork:** a gold fork with a sliver in its handle glowing in its element; it hums (its tines blur) more strongly as a shard nears.
- **Shattering:** glass and ice crack in a star from the centre, then burst into falling pixel shards that glint; a frostwidow's web turns white and drops like snow.
- **A tune lock:** a seal rune ringed by small carved notes (dots on lines, 5 × 3 pixels each), which light one by one as the right notes are played.
- **A swaying bridge:** it sways side to side by a few pixels in time with the marching, more with each step, creaking.
- **Bells:** bronze bells in towers, swinging on their headstocks; the clapper visible.

### The Pull

- **Lodestone:** a black-grey stone (Lodestone #3B3638, glint #6A6466) with iron filings bristling along its ends like short fur.
- **A compass:** a bronze case 6 cm across, a glass face, a dark iron needle with a gold tip that points to the tower; near the Threshold it wanders in slow circles; in a storm of the Pull it swings.
- **Coils:** copper wire wound in tight bands, black rubber-covered, around iron cores; powered, a small signal-blue lamp on the switch lights.
- **The iron that betrays:** iron objects within 3 m of a great coil tremble, then slide or fly to it and stick with a clang; a player in iron is dragged with their feet scraping.
- **A magnet lock:** a black iron plate on the door against a coil in the frame, a lamp showing whether it is powered.

### Memory-glass

- **The glass:** pale green-grey (Memory-glass #B8D4CC), faintly clouded, smooth on its cut faces, in a frame of wood or bronze. Blank, it shows only a faint reflection.
- **Waking:** a shimmer (#E2F5EE) runs across its face from the touched corner.
- **Recording:** a thin edge-light (#7FC8B0) runs slowly around its frame, like a fuse, showing how much is left; full, the edge stays lit.
- **Playing back:** the recording appears in the glass in pixel art one step coarser than the world, slightly green-tinted; each copy is coarser again.
- **The Darkness, unwilling:** a slowly turning black blot with two gold points.

## Firearms of the realm's own making

Each is built at true size, 32 texels to the metre, in its people's fittings (as for blades), at its grade.

| Firearm | Size | How it looks | When it fires |
| --- | --- | --- | --- |
| **Ember-lock musket** | 1.5 m long | A Firebrand musket: black-iron barrel (#2C2A2D), dark stock with ember-red inlay (#E4572E), and in the lock a black-iron jaw holding a red fire sliver (#D7263D) that glows faintly always | The sliver flares (Ember-lock glow #FF6B3D), the pan flashes, a big white smoke cloud |
| **Frostbore rifle** | 1.2 m | A bolt rifle, its barrel sheathed in a bronze jacket frosted white at its edges, a blue frost sliver (#4A90E2) in a socket at the jacket's middle, fur-wrapped grip, knotwork on the stock; a small hinged mould in the butt | Frost mist curls off the jacket; rime shot leaves a short glittering trail (Rime shot #D9F0FB) |
| **Rootcannon** | Barrel 2 m; carriage 2.5 m | A trunk of ironwood (bark #3F3A33, leaves #4C6B3A) as thick as a body, its bark ridged and twisted around the bore, a few living leafy twigs sprouting along it, the bronze liner's lip at the muzzle; on a wooden carriage | A deep boom and a smoke cloud; seed shells burst into a tangle of brown-green roots that writhe up from the ground |
| **Tide-harpoon** | 1.8 m on a swivel | A long bronze tube greened at the seams (#4FA38A), a round bronze housing at its back with a water core glowing aquamarine (#4FD1C5) through a porthole, a reel of white crawler-silk line, a barbed harpoon at its mouth | A jet of white water bursts behind the harpoon; the line pays out in a curve |
| **Gale rifle** | 1.3 m | A slender rifle of pale wood and silver, a long bronze tank under the barrel with a pale-gold light-and-air sliver (#F4E9C1) in its intake; feathers carved on the stock | A soft puff of air rings out from the muzzle as pale pixels; no smoke |
| **Knell pistol** | 0.35 m | Narrow, black (#141217) with silver fittings, a raven-beak butt, a black death-and-decay sliver in its frame showing a violet sheen (#2A2433) | No flash: a small grey-violet puff that drains colour where it hangs |
| **Coil gun** | 1.3 m, with a battery box 0.4 m | A bronze barrel ringed by twelve fat black coils, copper showing between them, a cable to a riveted iron battery box on the back with a small gauge and a signal-blue lamp (#3FD0E0) | The coils light in a running line from breech to muzzle (signal blue), a sharp crack, no smoke |
| **Starsteel needle-gun** | 1.4 m, very thin | A long thin barrel, a slim stock, the needles blue-silver (#8FA6C8) glinting (#E6F0FF) in a clear tube along the side | A faint whip-crack; the needle seen only as a one-pixel glint |
| **Sun lance** | 1.6 m; mirror fan opens to 1 m | A copper tube with three lens rings, and a folding fan of silvered mirrors (#D8DDE2) on a bronze frame that opens like a peacock's tail behind it | The mirrors flash, and a beam (Sun lance beam #FFF4C2) runs straight to its target, wavering at its edges; what it touches smokes and glows |
| **Bellshell horn** | 1.2 m | A great spiral horn of bellshell (cream #E9DCC2 with rust-red bands #A0552E) mounted on a bronze-fitted leather bellows-stock | The bellows heave; a cone of air shimmers; glass and ice in it shatter; the deaf-setting rings show the note |
| **Cinderhose** | Lance 1 m; tank 0.6 m tall | A blackened copper tank on a back-frame, a hard black rubber hose, a lance with a small blue pilot flame at its nozzle | A rope of burning blackmarrow (core #FFB347, flame #F28C28, soot #1C1A19) arcing out and splashing into clinging fire |

## Alchemy

The look of The Art of Alchemy (main tab). The stations (still, herbalist's bench, athanor, brewery, chandler's pot, powder bench) are drawn as in The Stations of the Realm. Colours are in the Colours tab under Alchemy.

### The colours of the virtues

A potion takes the colour of its strongest virtue. A second virtue shows as a thin band of its colour at the top of the liquid (2 art pixels), a third as a few drifting specks.

| Virtue | Colour | Virtue | Colour |
| --- | --- | --- | --- |
| Mending | Rose red #C8414B | Ward | Slate blue #4A6278 |
| Vigour | Amber #E0A030 | Calm | Lavender #A99BD0 |
| Warmth | Orange #E8742C | Fury | Crimson-black #5E0B12 |
| Chill | Ice blue #A8D8EA | Sleep | Dusk violet #3C2F5C |
| Sight | Moon silver-blue #B7C9E8 | Veil | Smoke grey #55525A |
| Breath | Sea green #4FA89A | Flame | Flame orange #F25C1B, glowing |
| Cleansing | Pale green-white #D8EDD0 | Venom | Sickly green #6E8B2A |
| Swiftness | Yellow-green #B5D33D | Lightness | Pale sky #E4EEF8; the liquid rises in the vessel, pressing at the cork |
| Might | Deep red-brown #7A2E1F | Clarity | Ink blue #2F5DA8 |

**The three principles,** when drawn out in the athanor, are three small heaps or pools: salt a dull white powder #EDEAE2, sulphur a yellow powder #E3C93B that smokes faintly, mercury a bead of liquid metal #C7CDD3 that rolls and shines.

### A brew at work

The flask on the still is 20 cm across; its liquid is drawn in 8 × 8 art pixels, enough to read every stage.

| Moment | Look | Length |
| --- | --- | --- |
| Blackening | The liquid goes black #141012, with slow darker swirls; bubbles rise | 10 to 20 s |
| The peacock's tail | The surface flashes through teal #1F6F8B, green #2E8B57, violet #6A3D9A and gold #D4AF37 in a turning fan of 1-pixel bands, with a faint sound like a struck glass | 3 s (6 for a master) |
| Whitening | The liquid clears to a milky white #F0EEE4, then to clear | 10 s |
| The virtue's colour | Colour blooms from the bottom up | 5 s |
| Browning, if left too long | The colour dulls to brown #6B4A2B from the edges in | 10 s |

Drops run down the still's beak into the receiver one at a time (1 art pixel each, one every 2 s), already the potion's colour. The heat shows under the flask: water bath steaming, ash bath grey with a red core, sand bath pale sand shimmering, open flame as the fire itself, the slow heat as a dark heap of dung or a dim shard's glow.

### The vessels

Every potion form has its own vessel, so a player can tell what a thing is by its shape before reading its label. Glass is #CFE8E6 (the realm's glass), amber glass #7A4A12, cork #9C7A54, wax seals #7E1F23.

| Form | Vessel | Size |
| --- | --- | --- |
| Draught | A round-bellied glass vial with a cork | 9 cm tall, 4 cm wide |
| Tincture | A small square bottle of amber glass with a glass dropper | 6 cm tall |
| Cordial | Drunk from ordinary cups and mugs; the drink takes a faint tint of its virtue's colour | As the cup |
| Salve | A shallow round tin, the salve inside the virtue's colour, matte | 6 cm across, 2 cm deep |
| Poultice | A cloth pad bound with string, stained with the herb | 10 × 10 cm |
| Oil | A small clay pot with a brush through its lid | 7 cm tall |
| Philtre | A tiny vial, thin as a finger | 5 cm tall, 1.5 cm wide |
| Flask | A thin round glass ball with a wax-sealed neck; its liquid glows faintly through the glass | 10 cm across |
| Vapour | A cone of incense or a short fat candle, the virtue's colour | Cone 4 cm; candle 8 cm |
| Elixir | A tall slim phial wound with fine gold wire, stoppered in glass | 11 cm tall |
| Quintessence | A tiny sealed glass bead, the colour so strong it looks solid | 2 cm |

**Grades show in the liquid:** crude is cloudy, with 1-pixel specks of sediment at the bottom; plain is clear; fine is bright, one step lighter in the palette; masterwork holds a faint light of 2 art pixels at its centre; perfect has a slow swirl, one cluster of pixels circling every 4 s, that never settles.

**Labels** are small parchment tags (#E9DFC7) in the maker's hand (ink #2A2420), tied round the neck. An unlabelled vessel shows only its colour.

### Using a potion

- **Drinking** (2 s): the cork is pulled with the thumb, the vial tipped back. A ring of the virtue's colour (1 art pixel thick, 1 m across) spreads from the drinker's feet and fades in 1 s.
- **While it works,** each virtue shows faintly: Mending a few rising rose pixels; Warmth a heat-shimmer; Chill a breath of frost from the mouth; Sight the eyes catching light in the dark; Veil the drinker's outline breaking into dither; Lightness a slow drift when falling, with pale pixels trailing; Might and Fury a red edge on the outline; Swiftness short yellow-green streaks behind the feet; Sleep the eyes heavy. Nothing else: no icons over heads.
- **Salves and oils** (4 to 6 s): rubbed on, or brushed along a blade, which takes a sheen of the virtue's colour along its edge until its strikes are spent.
- **Flasks** shatter into glass glints and burst into a cloud of their colour (frost a white flash and ice on the ground; venom a green cloud #6E8B2A; smoke a grey cloud #55525A; flash a white burst #E8FFE0 that fills the view of those facing it).
- **Vapours** rise as a thin coloured thread from the cone, then fill the room as a dithered haze of the virtue's colour, 1 in 8 pixels.
- **The overflow:** the drinker doubles over; every virtue's sign goes out at once.

### Mishaps

- **Sludge:** the liquid turns a flat grey-brown #6B6A60 and sinks; bubbles stop.
- **A cracked flask:** a white crack line runs across the glass, and the liquid leaks out.
- **A burst:** a green-white flash #E8FFE0, glass shards flying, the bench catching fire.
- **Fumes:** a haze that thickens near the ceiling: sulphur's yellow #D8C34A, spores pale green; quicksilver's fumes cannot be seen, only a faint shimmer of the air (#C7CDD3 at 1 pixel in 16).

### The Great Work and the Stones

The vessel is the philosopher's egg: an egg-shaped sealed glass vessel 25 cm tall, seen through the athanor's mica window. Its contents follow the stages: black #141012 (nigredo), the peacock's tail for its hour, white #F0EEE4 (albedo), yellow #F6D58E (citrinitas, the heavenly heights' morning gold), and a red that deepens through the night (#A3121C, rubedo).

- **The White Stone:** chalk-white #F4F1E8, as big as a thumbnail (2 cm), a little translucent at its edges, with a soft white glow #FBFAF5 of 2 art pixels around it.
- **The Red Stone:** small and heavy (2.5 cm), red as a coal #A3121C, with a slow red glow #FF4A3D that brightens and dims every 6 s like breathing. Each use spent leaves a small pit in it; at the last it crumbles to red dust.
- **At a Heart:** the dissolved use runs into the Heart's light as a red thread, and the Heart's light shifts one step towards its gentler temper's colour over 10 s.

### The great secrets

- **The alkahest:** a clear liquid with a faint blue shimmer #DDF3F7, held in a memory-glass vial (#B8D4CC). It creeps slowly up the vial's sides against gravity. Where it touches matter, the matter crumbles into three kinds of mote (salt's white, sulphur's yellow, mercury's silver) that sink to the floor.
- **Palingenesis:** inside the sealed vessel, the plant's ghost is a pale green glow #CFFFE8 in its own shape, flickering; on a claim, burned ground greens again from its centre outwards over a minute.
- **The homunculus:** 8 cm tall, of pale clay-like flesh #D9C4AE, smooth and without hair, with large dark eyes #3B2F2A and no mouth. It moves in short hops, carries things over its head, and sits by the fire it tends. When it dies it crumbles to a small heap of salt.
- **The tincture of the seven lights:** a phial in which seven thin layers of colour lie one above another (the seven lights' metals: gold, silver, iron, quicksilver, tin, copper, lead), never mixing until shaken.

### Pages of the art

Forgotten recipe pages are parchment (#E9DFC7, browned at the edges) written in faded ink, with small emblem drawings in the margin: a green lion, a black crow, a peacock, a red man and a white woman, a serpent eating its tail. A lexicon page has two columns, cover names on one side and drawings of the true ingredients on the other. A player's own recipe book in their cover names shows its words as script that is unreadable to anyone not taught.

### Ingredients

Each ingredient has a 32 × 32 icon drawn as itself: herbs in tied bundles; dusts in small paper twists or glass jars; remains as what the Creatures tab names (pearls, wings, sap in a stoppered horn, ice that smokes with cold). Dried ingredients are one step darker and shrunken. Quicksilver is always carried in an iron flask, cinnabar as red ore #B22222.

## The dark arts and shadow-weaving

The look of The dark arts and Shadow-weaving (main tab). Colours are in the Colours tab under Dark magic and shadow.

### The dark arts

Dark arts are cast like death-and-decay spells (Magic): the staff's head darkens, grey motes gather. Each art has its own sign:

| Art | What is seen |
| --- | --- |
| Drain | A thread of grey #8A8F99, 1 art pixel wide, from the staff to the target, with red pulses #9E2A2B running back along it to the caster, one every half-second |
| Wither | Grey-brown rot spreads over the thing from the touched point outwards; wood darkens and splits, rope frays, leaves curl and fall |
| Dread | A ring 8 m across on the ground of slow-moving darker pixels, as if the light had thinned; beasts in it turn and run |
| The last breath | The caster's view goes grey, narrows to an oval, and plays the dead's last 10 seconds without colour, with a soft ringing |
| Shade-binding | The shade is pulled into a black glass lamp (#0B0B0F, 20 cm tall, square, iron-bound); inside it glows a dim blue-grey #5E7A86 and presses at the glass |
| Raising | The carcass jerks upright, its eyes lit a cold green-white #7FD1B9; it moves too smoothly, like a monster |
| The hunter's mark | A small black hand-mark appears on the target's back for 1 s, then is gone; the caster sees a faint grey line pointing to them at the screen's edge |
| Hex | The target's outline flickers grey for 2 s. A hexed player sees a small grey sign of the hex in their journal, nothing on the screen |
| Hollow ward | A sign scratched on the threshold, glowing faint violet-grey #6B5B7B in the dark; it flares when crossed |
| The black rite | On the walls, shades rise, each lit from within a pale blue #8FB5C9, standing in a row along the battlements |
| Severance | A black cut across the air, 1 m long, and a sound like a snapped string |

**The Stain** shows as a haze of grey-violet pixels #4B4453 round the body, 1 in 16 pixels at Marked, 1 in 8 at Darkened (with the eyes black in bright light: 2 art pixels each), 1 in 4 at Hollowing. Only those who can see it (moonstone, alchemy or channelling 50) see the haze.

**Hex tokens** are small figures 8 cm tall of bone, dark wax #3B3530 or black glass, bound with thread round the target's hair or cloth; broken, they crumble to grey dust.

**Grimoires** are Forgotten black tablets (the black glass of the Underneath, 30 × 20 cm) cut with dense script that glows faintly grey-violet in Dark and Black light and is unreadable in Bright light.

### Shadow-weaving

**The tell.** A weaver's shadow follows them a quarter-second late. The game draws every shadow on the ground as a hard-edged pixel shape; a weaver's moves a frame behind.

| Technique | What is seen |
| --- | --- |
| Gloom | The light within 5 m drops a step, the edges of shadows creep outwards like spilled ink |
| Shadow-sight | The weaver's view of dark places brightens to Dim, drawn in greys and violets only |
| Cling | The weaver sinks into the shadow, which deepens to woven shadow #0D0C12; only a faint edge of umbra violet #5B4A7A shows where they are, seen by those who look hard |
| Shadow-step | The weaver drops into one shadow and rises out of another: a trace of dark pixels #2A2633 hangs between them for half a second |
| Grasp | The foe's own shadow rises up their legs as black hands to the knee |
| Snuff | Every flame within 10 m bends towards the weaver and goes out together; thin smoke rises |
| Shadow-shape | Shadow pours up into the shape (bridge, wall, hand, rope), flat black with a violet edge of 1 art pixel; in Bright light it boils away into dither in half a second |
| Shadow-theft | The foe's shadow peels off the ground and flies to the thief's hand; the foe casts none until it returns |
| Puppet | A creature's shadow stands up off the ground, its own shape in black, and turns on it |
| The veil of night | A dome 15 m across of near-total black #050407, its edge a ring of violet dither; inside, only light-and-air magic shows |
| Shade-walk | The weaver slides into shadow and is gone; along the path, shadows ripple once, one after another |
| The double | The weaver's shadow stands up as a flat black figure of their own shape with two faint violet eyes #8B7FB0, holding a shadow of their weapon |
| Eclipse-heart | The weaver becomes a figure of woven shadow, edged in violet; blows pass through them as through smoke |

**Light steps on screen.** The five steps are the look's own light steps: Blaze washes colours to their lightest palette step; Bright is the normal palette; Dim is one step darker; Dark two steps darker with cool greys; Black leaves only outlines and lit things. A weaver's umbra bar is drawn under the flow bar in umbra violet, filling as the light falls.

## The living realm

The look of the Five systems of the living realm (main tab). Colours are in the Colours tab under The living realm.

### The living land

- **Stock states:** a Teeming tract shows herds in the open and many tracks; a Thinned one shows few, distant beasts; a Vanishing one only old tracks and droppings; a Gone one none, and the quiet of no birdsong.
- **Turned predators:** wolves seen at the edge of fields at dusk, torn fences, a stable door hanging open.
- **Forests below 30% cover:** stumps in rows, bare earth #6B5838 between them, gullies cut by rain.
- **Fouled rivers:** foul water is a dull olive-brown #5A5A3C with dead fish (silver-white 2-pixel shapes) at the edges; silted rivers run brown #8A7350; quicksilver-fouled water has a faint metal sheen #A9AFB5 on its surface; tar burns on water in low orange flames.
- **Settling ponds and reed beds:** square stone ponds with still green water; reed beds as dense pale green stalks.
- **The grey cough:** players cough (a small animation every minute); in a sick town, doors are marked with a chalk cross #F2F2EA; a town in quarantine closes its gates and hangs a yellow cloth over them (Yellow, 1,100 °C step's yellow #F5B43C).
- **Murrain:** sick herd beasts stand with heads low and coats dull.
- **Blight:** crops brown and wilt in patches #7A6A3A that spread from field to field.
- **Wildfire:** a front of flame #FF8C2E moving with the wind, smoke drawn in dithered grey, burnt ground #2B2522 behind; a few real days later green shoots #7FA34A come through the ash.

### Supplies and sieges

- **A guttering hearthfire:** its flames sink to dull embers #5A2A1A; no light reaches the square.
- **Stores:** a granary is a raised timber building on stone mushroom-shaped legs (to keep rats out); a cistern a stone-lined pit with a roof; a woodstore an open-sided shed stacked with logs; a powder magazine a squat stone building with thick walls and an iron door painted with a red flame sign; an armoury a long building with barred windows.
- **A cut road** shows on the market board as the road's name crossed through.
- **A war camp:** tents of pale canvas #B8A98A round a banner pole and a camp hearthfire, ringed with stakes.
- **Lines:** earthworks #6B5838 in long banks 1.5 m high; gabions as wicker baskets of earth 1 m tall in a row.
- **Sapping:** a bowl of water on the ground shows ripples when diggers are near.
- **The parley banner:** white cloth #FAFAF7 on a pole, 1 m square, with an oath rune in rune gold #E9C46A at its centre.
- **A baggage train:** carts piled high under tied canvas, with spare wheels lashed to their sides.
- **Delvers' camp:** a small ring of stones in a cave with a low fire, bedrolls round it, and a rope running back towards the surface.

### The Darkness's acts

His acts keep the look set under His powers. The new ones:

- **A quarry:** the named player's place shows on every map as a small black-and-gold eye (#0A0A0A and #DBA83D).
- **A trial board:** a parchment notice that appears at every hearthfire, edged in black and gold, with the trial's terms in the realm's font.
- **A gift:** the item gains thin black-and-gold veins across its surface.
- **A severed shadow:** the weaver's shadow falls still and ordinary at once, with a sound like a snapped string.

### The road to the Reforging

- **Sign 1:** at dusk, every Heart flickers white (Veritas white #F8F8FF) three times.
- **Sign 2:** a thin white line #EEF3FF glows along every Vein towards the Glass Flats for one night (seen through moonstone, and faintly by all).
- **Sign 3:** the deepest panes of the Glass Flats glow all at once, every pane showing the Fall.
- **Sign 4:** for a season, Vein-taps glow a tenth brighter.
- **Sign 5:** every Heart hums at night (a low note heard across its glow).
- **Sign 6:** in the Underneath, every monster stops still and turns its head towards the foundations.

## Vampires, age and rebirth

The look of Vampirism and The span of a life (main tab). Colours are in the Colours tab under Vampires, age and rebirth.

### A vampire

A working model of all this is built by fteqw/tools/make\_vampire.py and shown on the preview page "Vampire of the Realm" (25 October 2026): one of the Kindled, 1.8 m, as a mortal (skin #D2A98A, brown eyes #4A3324) and with the Blood, through every stage of the Beast below, with mist form and bat form, in light and in darkness. The vampire breathes not at all and blinks seldom (every 7 to 16 s against a mortal's 2 to 6 s), and holds very still between movements. His clothes are only an example of what a player might wear: a knee-length coat of dark wool (#1C1A20, edges #2C2832) with a high, stiff collar standing behind the neck, a crimson shirt (#5C0F1A), dark trousers (#141218), knee-high boots (#0E0C10) and a dull bronze buckle (#6A5A3A). At Ravening his lips go grey (#8A8082), and while Unleashed the dark red outline is one art pixel wide all round the body.

- **Eyes:** red #B0141E, the whole iris (2 art pixels each at the default zoom); in Dark and Black light they glow faintly brighter #E0303A, the only light on the face.
- **Skin:** every skin tone is drawn two palette steps paler and greyer, towards vampire pale #E6E1DC, with no flush at the cheeks. The player's own painted skin keeps its pattern; only the tones shift.
- **Fangs:** two white pixels below the lip, shown only while feeding.
- **No reflection:** mirrors, still water and polished metal show the room behind them, empty. Memory-glass shows a hole of glass colour where the body stands.
- **The Turning:** night one, the face a little flushed and damp; night two, red rims round the eyes (1 pixel); night three at dawn, the change done in a single frame as the sun rises.
- **Masquerade** returns the old colours entirely; a moonstone shows the red eyes through it.
- **Ranks** show only in bearing: a Fledgling moves as before; an Elder holds very still between movements; an Ancient moves a frame too smoothly, like a monster (The look of monsters).

### The Blood at work

| What | What is seen |
| --- | --- |
| The Bite | The vampire leans to the victim's neck; a pulse of dark red #7A0A12 runs from the victim to the vampire once a second; a few red pixels fall |
| The sun | A sting: one or two pale smoke pixels #CFC7BE rise from the skin. Sun-sick I and II: thin smoke from the face and hands, growing. III: the skin darkens at the edges and smoke pours off. IV: small flames at the hands and face |
| The true death by sun | The body blackens, then falls to a heap of grey ash #6E6A66 that blows away over 10 s |
| The true death by silver or stake | The body ages in one breath, greys, and stiffens; then the red leaves the eyes |
| Blood-mending | The wound closes with a dark red seam that fades in 2 s |
| Blood-boil | The target's veins show dark red through the skin for the 3 s |
| Mist form | The body dissolves into low pale grey mist #9C98A6, dithered, that flows along the ground and under doors |
| The swarm | The body bursts into 20 to 30 bats #1A1418, each a 4-pixel shape, that wheel and gather again |
| Nightfall | A dome of dimmed light 50 m across, its edge a soft ring of dither; lamps inside still burn |
| Mesmerise | The vampire's eyes flare red for an instant; the dazed player's eyes go blank (their pupils vanish for the 3 s) |
| Call of the night | Bats, rats or ravens pour in from the edges of the view; wolves howl first |
| Stone sleep | The fallen body turns grey stone in a second, cracks and crumbles |
| The Crimson Moon | For vampires only, the full moon is drawn deep red #8E1B22 and lights their view with a faint red tint |

**Siring.** A siring bite looks like any Bite, held longer; at its end the victim's eyes flash red once (1 frame) and the bite marks on the neck stay as two dark red dots #7A0A12 through the Turning. When the Blood slips by accident, the same flash shows, and the biter's eyes flare. **Generations** show only in the red of the eyes: a sire's are the full vampire red #B0141E, and each generation down is one step duller towards the shades' grey.

**The powers of the Blood:**

| Power | What is seen |
| --- | --- |
| Blood sense | For the vampire only: living things behind walls show as soft red pulses #7A0A12 beating at their heart, brighter for the wounded and the bitten; engine hearts show as a small grey tick |
| Unnatural strength (the seize) | The vampire's hands lock on the foe's shoulders; both stand still, the foe straining |
| Night speed | The vampire blurs: three fading after-images of dark pixels along the 8 m, gone in half a second |
| Dark mending | Wounds close slowly in dark places, with a faint dark red seam |
| Mist form | As set above: low pale grey mist #9C98A6 hugging the floor, a little red glint where the eyes were; it pools against a barred threshold like water at a wall |
| Bat form | A single great bat, 1.2 m across the wings (1.8 m for an Ancient), body 30 cm, fur of near-black #1A1418, wing membrane dark red-grey #3A2A30 with the finger-bones showing as darker lines, small red eyes #B0141E. Wings beat about three times a second in level flight and fold for a dive; it hangs upside down to perch, wings wrapped. The change takes 1 s: the body folds down into the bat in a burst of dark pixels |
| Echo-sight | In bat form the vampire's view turns to greys drawn in rings that pulse outward from them, every surface outlined in pale grey as each ring touches it |

### Coffins and crypts

- **The coffin:** 2.0 m long, 0.6 m wide, 0.5 m deep, six-sided (wide at the shoulders). Rough: plain pine boards and nails. Plain: oak, with bronze handles (#A97142). Fine: dark oiled oak with carved edges. Masterwork: jungle wood with a carved lid (a sleeping figure, or the lineage's sign), crimson lining #5C0F1A. Perfect: as masterwork, with fine bronze filigree. Never silver.
- **Grave-earth:** dark soil #3E3428 in a small leather pouch at the belt; a handful lies at the coffin's foot.
- **At rest:** the lid closed; a resting vampire cannot be seen inside. When they rise, the lid slides aside from within.
- **A crypt:** a low stone room, often vaulted, with a single coffin on a stone bier; dust on the floor shows footprints.
- **The Crimson Chapel:** a roofless Forgotten nave in black stone (#16141A), its stone seats along both walls; only vampires see the seats, each faintly outlined in red.

### The lines' marks

Each line's mark (The lines of the Blood) is drawn small and exact: a **frosting breath** as 2 or 3 pale pixels #E8F6FF at the mouth every few seconds; **cold iron** has no look, only a sound; **pooling shadows** deepen by one step within 1 m of them; the **throat sigil** is a 3 × 3 pixel glyph in dark red #7A0A12, each line its own, shown only while they feed; **ringed eyes** carry a 1-pixel ring of the line's second colour round the red (the Drowned Rose's is rose #C2183C); **guttering candles** dip their flames as the vampire passes within 2 m. The founding lines' other marks: the Ashen Vein's grey ash falling from their hems (#6E6A66); the Weeping Lace's tears of blood, two red lines down the cheeks while feeding; the Hollow Wing's sleeping-places hung with small bats.

### The Beast's stages

| Stage | What is seen |
| --- | --- |
| Restrained | As any vampire |
| Stirring | Fang tips show (1 white pixel each) even with the mouth closed |
| Hungering | Fingers lengthen into claws (2 dark pixels each, #2A1A1C); the eyes sink into shadow #3A2028 that even Masquerade cannot hide up close |
| Ravening | The face turns: grey skin drawn tight over the bones (vampire pale two steps greyer), long fangs, red eyes with no whites; the posture hunched |
| Unleashed (Wretched) | As Ravening, with a dark red outline #5A0E14 round the whole body; on maps, a small dark red skull |
| Frenzy | A red pulse at the edge of the vampire's own view, a heartbeat sound; while it holds, their movement blurs like night speed |

### The deeper Blood

The look of The deeper Blood (main tab). Colours are in the Colours tab under Vampires, age and rebirth.

| What | What is seen |
| --- | --- |
| An echo | Only the vampire and those who look closely see it: a 1-pixel glint of the echo's colour in the red of the eyes for the hour. Ember-blood an orange glint #E0662A; Tide-blood a blue-grey sheen on the skin #3F7FA8 when wet; Root-blood faint green-brown veins at the temples #4E5A2E; Sky-blood a pale gold rim to the iris #E9D9A0; Grave-blood a violet-grey tint at the lips #4A4656 |
| Curdling | The vampire doubles over for 5 s; 3 or 4 dark red pixels #7A0A12 fall from the mouth |
| A vintage | A flask of black glass #141016, 18 cm tall, round-bellied with a long neck, sealed with dark red wax #7A0A12 stamped with the land's sign; laid on its side in racks in cellars |
| A mirrorling | In a mirror, still water or polished metal only: a still figure standing behind the looker's shoulder, in the vampire's mortal colours drawn two palette steps greyer, its outline broken by a 4 × 4 dither so it seems half there. It never moves while watched; between glances it is a step closer. When called by candle, a warm rim of candlelight #F2C46A outlines it, its head turns slowly, and its lips move for 10 s |
| A shattered mirrorling | The broken glass shows the figure in every shard for an instant, then each shard goes dark |
| A reclaimed reflection | The vampire's reflection shows their true face: the Beast's stage as it is, whatever they look like outside the glass |
| The borrowed face | The victim's face exactly, but with a seam: once every few seconds, to anyone within 2 m, a 1-pixel line of dark red-grey #3A2028 flickers along the jaw for a single frame. A moonstone shows the vampire's own face through it |
| The hollow name | The one whose face was taken: their name, when looked at, shows as a blank line of grey #6F6B66 |
| Torpor | The body lies grey (#8E8A88), the skin drawn tight, the eyes half open and dull red; no breath; once a minute a single dark red pixel #7A0A12 pulses at the throat |
| Waking from torpor | Blood poured between the lips; the grey runs out of the face from the mouth outward over 2 s; the eyes brighten red |
| The Red Dream | The realm drawn in desaturated greys, its sky a dithered fall from deep red #3A0A0E overhead to black-red #12060A at the horizon, every edge lit by a thin rim of crimson #8E1B22. The Forgotten's tower stands whole at the centre, its windows dark. Dreamers are drawn as dark silhouettes with only their eyes in colour; sleeping mortals as pale shapes #C9C2CC; blood shed in the last day as a red glow on the ground; the Hearts as tall pillars of their own glow |
| Dream-marks | Words cut into the dream's stone, glowing dark red #B0141E, fading over seven days to grey |
| Sanguinite | A dark red stone #5E0A14, the size of a fingertip, with one lit facet #A3172A and a few bright flecks #E0303A deep inside, warm-looking even in cold light; usually set in black iron #1E1C20. It crumbles to grey dust at its vampire's true death |
| The crimson elixir | A small vial of black glass #141016, its contents dark crimson #8A0E1E, thick as syrup |
| Grave-ash | Grey ash #6E6A66 flecked with dark red motes #4A0C14, kept in small lead boxes; strewn across a threshold it lies as a thin grey line that does not blow away |
| An ashen edge | A blade's edge dulled to a matt grey streak #8A8580 along its whole length, flecked dark red |
| Archaisms | The midnight stillness: at midnight the figure freezes mid-step for 10 s. Shadowless: no shadow is drawn at all, in any light. Moon-bound: at the full moon the eyes' red brightens one step and the bat form is drawn half again as large. Old speech: their words to mortals appear in the Forgotten's angular script. The rest have no look of their own |
| A coffin on the road | A long crate of rough boards or a tarpaulin-wrapped shape on a cart, in a hold or under an airship's deck, never opened by day; a pouch of grave-earth tied to it |

### The Court, domains, diablerie, ghouls, estates, plague nights and the relics

Nothing here is ever labelled on the screen; every sign is drawn in the world for players to read.

- **A blood oath:** a drop of dark red #7A0A12 falls on the oath rune, which glows rune gold then turns red for a moment. A broken blood oath: the breaker's veins show dark for a second; their childer, wherever they are, shiver.
- **A judgement:** the sires at their seats in the Crimson Chapel raise their hands; the judged's seat (if any) darkens. **The dawn** sentence: at the next sunrise the judged's skin smokes at once as at Sun-sick III.
- **A domain's sigil:** scratched in stone at a town's highest point, a 5 × 5 pixel glyph of the line in dark red, seen only by vampires.
- **Diablerie:** the drinker's eyes gain a thin black ring #0A0A0A round the red (1 art pixel); two rings for two such deaths. Only vampires and Vigil 75 hunters see it.
- **A ghoul:** slightly flushed, eyes rimmed faint red #8E2A30, veins a little dark at the wrists; in craving, pale and shaking.
- **An estate:** a tall dark house in the gothic manner, narrow windows lit by candles, a chapel with a black stone altar, a gallery of portraits in heavy frames whose painted eyes follow intruders (the eyes move 1 pixel to track them).
- **Plague nights:** the Hearts of the land burn bright for three days; a faint red ring circles the moon (the crimson moon's colour #8E1B22, 1 pixel thin); dogs pace and whine.
- **The Countess's coffin:** long and narrow, black lacquer #120E10 over ancient wood, its lid carved with a sleeping woman whose face has been worn smooth. **Her mirror:** an oval of dark silver-black glass #2E2C33, 60 cm tall, in a frame of black iron roses; it shows the room but never its holder. **Her diary:** a small book bound in crimson leather #4A0C14, its clasp a silver-free bronze hand; its pages are written in the Forgotten's script, which only a vampire can read.

### The hunters

- **Hallowed silver** has a faint warm sheen #E4E7EA over the silver's brightness; a hallowed blade's edge glints once when drawn.
- **A salt and silver line** across a threshold: a thin white line #F4F3EE with silver specks, 1 art pixel wide.
- **The dawn lantern** throws a warm white-gold light #FFEFC2, harder-edged than a lamp's, and a vampire in it smokes.
- **Grave-scent:** for the hunter only, footprints glow a faint grey-green #7A8F6A on the ground, fading over 10 minutes.
- **Cold sense:** the hunter's own view frosts faintly at its edges when a vampire is near.
- **The coffin's road:** a faint line of the same grey-green pointing the way, like a compass needle at the screen's edge.
- **Dawn's oath:** a burst of sunrise light around the hunter, 15 m across, for 10 s, gold #F6D58E at its rim.
- **A chapterhouse:** a stone hall with a squat bell tower and a bronze bell (#A97142); silver-barred cells in its crypt; a library of hunters' books with silver clasps.
- **Hunters' dress** (by custom, not law): long dark coats, wide hats against the sun's glare, silver at the throat, stakes in a bandolier, a small round mirror at the belt.

### Hunters' tools

Stakes are 40 cm of pale oak or dark ironwood, sharpened, the top bound with cord. Hunters' mirrors are small, round, 8 cm, in a bronze rim. Silver chains are thin and bright.

### Age

- **Youth** looks as the player painted.
- **Elder:** hair turns grey to white #BDB8B0 over the elder stage (a step lighter each real fortnight), the posture a little stooped, the walk a little slower.
- **The last days:** the player's hearth glows softly at night; their dream comes as a pixel scene of their own life.
- **The passing:** at dusk the character sits or lies down where they are and is still; the body fades over a minute, leaving their gear.
- **The Rebuilt and the engine heart:** a fist-sized bronze housing set into the chest behind a small round window, with a faint green heartcell glow (#9BE07A) that pulses with each beat; a failing heart's pulse stutters.

### Rebirth

- **The gravestone:** a grey stone #6F6B66, 1 m tall, rounded at the top, carved with the old name and the dates of the span (by number and by the Year's name).
- **The shade on the Darkening's Eve:** the old character as a grey figure at their gravestone (the shades' grey #1C1E24, lit faintly from within), still and silent.
- **The reborn** arrive at the Threshold like any newcomer; nothing on them shows their past life, save an heirloom if they carry one.

## Rune-breaking

The look of Rune-breaking (main tab). Colours are in the Colours tab under Rune-breaking.

- **The Lattice:** a square grid of rune-cells on a black glow screen (#0E0D10), each cell 6 × 6 art pixels holding one machine rune in signal blue #3FD0E0. Cells the breaker has lined up glow brighter #9FF4FF along their path; the heart of the grid is a ring of seal runes in ward shimmer #D8E2FF. A Shifting warden makes the grid ripple and rearrange; a Baited warden's false heart pulses a little too evenly.
- **Trace** is a thin bar along the screen's top that fills from signal blue to warden red #D23A3A; at 100 it flashes and the grid goes dark.
- **A marked breaker** shows on the owner's reckoner map as a small red ring #D23A3A that fades over the hour.
- **The breaker at work** sits or crouches over their slate, its glow lighting their face from below in signal blue; by hand, they kneel at the machine with its panel open.
- **A line tap:** a copper clip (#B87333) the size of a thumb on a message line, with a short wire to the breaker's slate.
- **Ether ears:** a small bronze dish 15 cm across on a folding stand, turned towards a node.
- **A Rebuilt breaking by implant** stands still, eyes unfocused, a faint signal-blue flicker in their implant's lens.
- **A Biting warden's shock:** a white spark #FFF1C9 jumps from the slate; the slate's screen dies.
- **A sleeper waking:** the reckoner's lamps blink once out of rhythm.
- **A burnt reckoning core (Shatter):** smoke from its housing, valves dark, rune plates scorched.

## Shaping the land and the underground

The look of Shaping the land, and Holes, tunnels and the underground (main tab). Colours are in the Colours tab under The ground.

- **Ground cells** are drawn as solid blocks of their material, 16 × 16 texels a face (half a metre at 32 texels to the metre), with their land's palette: topsoil in the land's ground colour (forest #4E6B32 with a brown cut face), subsoil #6E5236, clay #9A5B3C, sand (the land's sand), gravel #8A857C with 1-pixel stones, rock in the land's stone, deep rock one step darker, the abyss floor as the Underneath's black glass #0B0B0F.
- **A cut face** shows its layers in bands, topsoil on top with roots (1-pixel pale lines) hanging from it. Ore veins show as specks of the ore's colour; gems as single bright pixels.
- **Fresh digging:** each cell breaks with a puff of dust in its colour and a few falling crumbs; rock gives grey chips and sparks when struck with iron.
- **Spoil heaps** are cone-shaped at their material's slope, the colour of what was dug, a little lighter (loose).
- **Loose fill** is lumpy and lighter; **rammed earth** #8C6E4E is smooth with faint horizontal layers every 10 cm; **dry stone** is stacked broken rock with dark gaps; **wet earth** #3B2C20 shines faintly after rain and slumps.
- **Water in a hole** rises a cell an hour, dark and still; seeping walls drip.
- **Tunnels:** timber props are pale oak posts and a cap beam every 2 m; tarred props are near-black #2E2620; stone arches show their voussoirs in the land's stone; iron beams are dark grey with rivets. A failing prop creaks and sheds dust before it gives.
- **A cave-in:** dust bursts from the roof, the cells drop in a rush, and a cloud of dust fills the tunnel for 10 s.
- **Foul air** is a faint dirty-yellow haze #6B6F4A, 1 pixel in 16, thickening near the floor; flames burn small and blue. **Firedamp** cannot be seen except through a moonstone, as a pale shimmer #9AA36A.
- **Air shafts** are square holes 1 m across, a column of daylight falling down them at noon; light shafts the same with a glass cap.
- **Mine carts** run on two iron rails 0.6 m apart on wooden sleepers; a wheelbarrow has one wheel and two handles; a tamper is a heavy wooden block on a pole.
- **Underground homes:** dug walls show their raw material; dressed rock is smooth and squared, lighter by a step, with fine tool marks; hidden doors match the face around them exactly, save a hairline seam visible only up close or through a moonstone.
- **Great works:** canals with rammed-earth banks and stone locks; dams of earth faced with stone; terraces as steps of dry-stone walls with soil behind; a healing hole in open land fills from its edges, grass returning over it.
- **Steam shovel:** a boiler on tracks with a long arm and a toothed iron bucket, steam puffing with each bite.

## Creatures of myth

The looks of the 151 creatures of Earth's myths are written in full in their own tab, The Creatures of Myth: size in metres, body, head and face, skin, fur and scale, every colour by hex code, how each moves and sounds. They follow every rule of this tab: 32 texels to the metre, hard light steps, dark outlines, the monsters' slightly wrong motion and faint light of their own; great ones are drawn with the care of the Lords of the Abyss.

## The screen

The Codex's On the screen rule holds: as little on the screen as possible. Everything drawn on it uses the same pixel art (2 screen pixels per art pixel), the realm's text colours (Words #E8E2D4 on Behind words #0E0D10, Quiet words #8C8578) and one pixel font.

### The first arrival

The first moment every newcomer sees, frame by frame. A new player begins in **first person**; the view they choose afterwards is kept for every later visit. Nothing on the screen explains anything (Nothing is ever explained).

| Time | First person | Third person (if the player rolls the wheel out) | Sound |
| --- | --- | --- | --- |
| 0 to 2 s | Black. Then a thin vertical line of soft white light grows in the centre of the dark |  | A low hum, like breath held |
| 2 to 5 s | The light widens into a column around the player; through it, blurred, the grey shapes of standing stones | The camera sees from above: a column of white light 1 m across falling onto the flat round centre stone of the Threshold, the thirteen stones in a ring around it | The hum swells, then fades |
| 5 to 7 s | The light thins from the top down and is gone. The eyes open on the forest: the view blinks once (two frames of black) | The player stands on the centre stone in plain clothes, empty-handed; their hair settles as the light leaves | Wind in the leaves, birdsong (by day) or crickets and an owl (by night), distant water if a river is near |
| 7 s on | The player's hands are at their sides, at the bottom of the view; looking down shows bare clothes, feet on grey stone and their own shadow. Looking up shows the forest canopy and, straight above, the tower | The camera settles behind and above at the default distance, facing the way the player faces. The Threshold's stones lean in around them; footpaths run away into the trees | The forest at that real hour and in that real weather |

**What is in view, whichever way they look:**

- **The stones:** thirteen grey granite stones (#7D7A75) 4 to 6 m tall, leaning slightly inward, lichen-spotted; at dusk their carved lines catch a faint rune gold (#E9C46A).
- **The paths:** worn earth paths, wider where more have walked, running out between the stones in every direction.
- **The forest:** as The forest above, in the real season and weather.
- **The sky:** the real hour's sky. Directly above, the tower: a thin dark spire by day, about 40 art pixels tall in third person (in first person, higher in the view, as it truly stands); by night a shape where no stars are, its highest windows faintly lit (#E8B04A) now and then.
- **Others:** perhaps another newcomer's column of light on the centre stone, or older players on the paths.
- **The screen:** nothing. No bars until health, stamina or flow changes; no words, no map, no marker. The only thing that answers the player is the realm.

**Rebirth** (The span of a life) begins the same way; nothing marks the reborn as different, save an heirloom if they carry one.

### The font

A pixel font of the realm's own, 5 pixels tall for capitals and 7 with descenders, drawn in the Forgotten's angular manner but easy to read; a larger 9-pixel version for headings and the journal's titles. Larger-text settings double it. No smooth fonts anywhere.

### What appears

| Element | Look | When |
| --- | --- | --- |
| Health, stamina and flow | Three thin bars, 2 pixels tall and 60 long, bottom-left: Health #B83232, Stamina #D9A441, Flow in the colour of the player's Heart; a darker trough behind each | Only when one changes; they fade after 3 s |
| Crosshair | A single 3 × 3 pixel cross in Words colour, only while aiming | When aiming a bow, gun or staff |
| Speech | Subtitles in Words colour, the speaker's name in their people's colour, at the bottom centre | When someone speaks nearby or a sound plays (with subtitles on) |
| A player looked at closely | Their name, title mark and any marks (outlaw, brand, bounty) in a small plate above them | Holding the look key on someone |
| Prompts | A small key sign (the key's letter in a 7 × 7 box) beside the thing to use | Only when close to something usable |

### The pack, the journal and the painter

- **The pack:** a leather bag opened flat on the screen, items laid on its floor by weight (heavier ones lower), each as its 32 × 32 icon; a weight line at the top fills as it grows heavy.
- **The journal:** a leather book opened full-screen, cream pages, the realm's own words in the pixel font in brown ink, small pixel drawings of runes, places and creatures the player has learned, the player's own notes in their chosen ink.
- **Maps:** held up in the hands in the world, not drawn as a screen overlay; the camera moves closer while reading.
- **The pixel painter:** a wooden easel-frame filling the screen, the canvas or skin at its centre, the realm's palette in rows below (the full Realm's Colours), tools down the side (pencil, fill, pick colour, line).
- **Menus:** dark panels (Behind words) with a one-pixel gold edge (Title gold), words in the pixel font, no icons but the item icons.

### Sizes everything is built to

| Thing | Size |
| --- | --- |
| Art pixel | 2 × 2 screen pixels |
| Texture density | 32 texels per metre (all world surfaces, characters, items) |
| Item icons | 32 × 32 pixels |
| Building grid | 0.5 m and 1 m |
| A Kindled | 1.6 to 2 m tall (default 1.8 m, about 58 art pixels at the default zoom) |
| The Darkness | 2 m tall, 1.8 m wide |
| A storey | 3 m; a door 1 × 2.2 m |
| Banners | 1 × 2 m (32 × 64 texels) |
| Rune marks | 5 × 5 pixels small, scaled up on stone |
| Maker's Mark on grade | 3 × 3 pixels |
| Light steps | Four tones per material |
| Animation step | 12 frames a second for creatures and effects |
| Dither | 4 × 4 ordered, fixed to the world |

### Keeping this tab true

Every new thing added to the Codex gets its look written here at the same time, in the same detail (the user's standing instruction, 20 October 2026): its size in metres, its colours by hex code from The Realm's Colours (adding new colours there when needed), its shape and materials, and how it moves.

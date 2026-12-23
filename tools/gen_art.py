"""Generates all game art with FLUX.2 klein 4B (Apache-2.0) in the local ComfyUI.
Usage: python tools/gen_art.py [name ...] [--seed N]   (no names = everything missing)
Raw images land in art/raw/img: <name>.png and <name>_mask.png for cut-outs.
"""
import json, sys, time, uuid, urllib.request, urllib.parse, pathlib
URL = "http://127.0.0.1:8188"
OUT = pathlib.Path(__file__).resolve().parent.parent / "art" / "raw" / "img"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = ("High-end modern 3D cartoon mobile game character render, chunky toy-like proportions, thick readable silhouette, "
         "big expressive eyes, glossy materials, vibrant saturated colors, soft studio lighting with subtle rim light. "
         "Full body, entire character visible with margin, centered, single character, plain flat light gray background, no text, no ground shadow.")
PROP = STYLE.replace("character render", "object render").replace("big expressive eyes, ", "").replace("Full body, entire character", "Entire object").replace("single character", "single object")
R = "The character is seen in three-quarter side view, facing and aiming to the RIGHT side of the image. "
L = "The character is seen in three-quarter side view, walking toward the LEFT side of the image, body and face turned to the LEFT. "
KEEP = " Keep the same character, same size, same position, same camera angle, same art style and the same plain light gray background."

# name: (width, height, prompt, reference image or None, cut out background?)
A = {}
def gen(name, prompt, w=1024, h=1024, cut=True): A[name] = (w, h, prompt, None, cut)
def edit(name, ref, prompt, cut=True): A[name] = (A[ref][0], A[ref][1], prompt + KEEP, ref, cut)

# ---- Defenders ----
gen("psu", R+"A cute living PC power supply unit: a chubby black metal box with a round fan grille glowing warm yellow as its belly, a happy smiling face above it, colorful cables as little arms, tiny feet, a glowing yellow lightning bolt antenna on top. "+STYLE)
edit("psu_b", "psu", "Make the character joyfully closing its eyes with a big open smile, the fan and lightning bolt glowing extremely bright yellow with small electric sparks.")
gen("mouse", R+"A living computer peripheral: a sleek black ergonomic wireless GAMING COMPUTER MOUSE device (not an animal, no ears, no fur), smooth plastic shell with left and right click buttons, neon-green glowing scroll wheel and RGB light strips, standing upright on its rear end, with two big determined cartoon eyes with angry eyebrows on its shell, a short round metal cannon barrel mouth pointing right, a braided USB cable as tail, two tiny feet. "+STYLE)
edit("mouse_b", "mouse", "The character is firing: the cannon mouth is opened wide and recoiling, cheeks puffed, eyes squinting, bright green glow inside the barrel.")
gen("heatsink", "Front view. A huge chubby living CPU tower cooler as a wall: stacked silver aluminium fins, copper heat pipes, a brown cooling fan as its tummy, thick eyebrows, stubborn brave face, tiny feet, wide and massive. "+STYLE)
edit("heatsink_b", "heatsink", "The character is damaged: several aluminium fins are bent and chewed off at the edges, bite marks, a worried face with a bandage.")
edit("heatsink_c", "heatsink", "The character is heavily damaged: most aluminium fins are bent, torn and missing, large bite holes, broken fan blade, dizzy crying desperate face.")
gen("bsod", "Front view. A small cute living computer monitor lying low and tilted back on the ground like a landmine, its screen is solid bright blue showing a sad face made of simple white shapes, a red blinking warning light on top, chunky black bezel. "+STYLE)
edit("bsod_b", "bsod", "The screen is turned off, dark black with a small gray spinning loading circle and sleepy closed eyes, the warning light is off.")
gen("aio", R+"A cute living liquid CPU cooler character: round transparent water pump head filled with glowing icy cyan liquid and a cool confident face with frosty eyebrows, two curved black hoses, a nozzle mouth pointing right, small radiator body with frost and snowflakes, tiny feet. "+STYLE)
edit("aio_b", "aio", "The character is spitting: nozzle mouth wide open and recoiling, cheeks puffed, eyes squinting, icy cyan spray glow at the nozzle.")
gen("energy", "Front view. A cute but insane living energy drink can: tall neon green and black aluminium can with claw-like lightning graphics and no letters, huge bloodshot crazy eyes, manic grin, steam and fizzy foam bursting from the open top, shaking, little arms raised. "+STYLE)
gen("gpu", R+"A cool living graphics card character standing upright: a big triple-fan gaming GPU with black and red metal shroud, sunglasses-like glowing visor eyes, confident smirk, a glowing red-orange laser lens cannon at the right side pointing right, RGB rainbow light strip, tiny feet. "+STYLE)
edit("gpu_b", "gpu", "The character is firing its laser: visor and laser lens glowing blindingly bright orange-white, mouth shouting, all fans spinning in motion blur.")
gen("keyboard", R+"A wacky living mechanical gaming keyboard character standing upright like a triple catapult: black keyboard body with colorful blank rainbow RGB keycaps with no letters, crazy happy eyes, a big toothy grin made of white keycaps, three spring loaded keycap launchers on its head aiming right, coiled cable tail. "+STYLE)
edit("keyboard_b", "keyboard", "The character is launching: mouth wide open yelling, the three spring launchers on its head are extended, eyes wide with excitement.")

# ---- Millionaires. Every pose is an edit of the first one. ----
# Walking is done in the game by swinging the cut-out legs, so only base + attack poses are needed.
BITE = "The character is now standing still and attacking: leaning forward to the left, both hands grabbing greedily toward the left, mouth wide open with teeth."
gen("investor", L+"A greedy cartoon millionaire zombie-like businessman: chubby body with big head, pale grayish skin, slicked back hair, monocle, bushy mustache, greedy tired eyes, dark navy pinstripe suit with a gold tie, dollar bills sticking out of his pockets, wide walking stride with arms stretched forward. "+STYLE)
edit("investor_e", "investor", BITE)
for s in ("", "_e"):
    edit("hardhat"+s, "investor"+s, "Add a big shiny solid gold construction hard hat on the character's head. Change nothing else.")
    edit("vault"+s, "investor"+s, "Put a big heavy round steel bank vault door with a spoked wheel handle in front of the character's left side as a shield, covering his chest, held by his hands. Head and legs stay visible.")
gen("crypto", L+"A smug young cartoon crypto bro riding a glowing hoverboard: backwards cap, orange mirrored sunglasses, gold chain with a big blank gold coin, purple puffer vest over hoodie, white sneakers, holding a phone, leaning forward in a surfing pose. "+STYLE)
edit("crypto_e", "crypto", BITE.replace("standing still and attacking", "attacking while standing on the hoverboard"))
gen("ceo", L+"A disgraced cartoon CEO: tall and skinny with a big head, bald with gray side hair, torn white luxury suit, red tie, gold watch, aviator goggles, a gold parachute harness on his chest, angry greedy expression, wide walking stride. "+STYLE)
edit("ceo_e", "ceo", BITE)
edit("ceo_air", "ceo", "The character is now hanging in the air from parachute straps going up from his shoulders, legs dangling, arms up holding the straps, screaming.")
gen("chute", "A shiny golden parachute canopy, open and inflated, seen from the front and slightly below, with thin ropes converging down to one point at the bottom center. "+PROP)
gen("bulldozer", L+"A chubby cartoon real estate mogul with a white cowboy hat, cigar and gold suit driving a small chunky solid-gold bulldozer with a massive front blade on the LEFT side, exhaust pipe, caterpillar tracks. Seen from the side. "+STYLE, 1152, 1024)
gen("jensen", L+"Funny exaggerated bobblehead cartoon parody of a graphics card tycoon villain: oversized head, silver hair, glasses, huge smug grin, enormous shiny black leather biker jacket with way too many zippers, black pants, holding a gigantic golden graphics card over his shoulder like a battle axe, wide walking stride. "+STYLE, 1024, 1152)
edit("jensen_e", "jensen", "The character is now attacking: swinging the giant golden graphics card down toward the left like an axe, mouth wide open laughing.")
edit("jensen_s", "jensen", "The character stands still proudly holding the giant golden graphics card high above his head with both hands, golden light rays, mouth open yelling triumphantly.")
gen("boss", L+"A gigantic walking data center robot boss: a menacing dark gray server building with rows of glowing blue and red server racks as its body, cooling fans and smoking chimneys on the roof, a huge monstrous mouth with server rack teeth facing LEFT, four thick mechanical spider legs, cables hanging. On top in an open cockpit sits a small funny exaggerated bobblehead cartoon parody of a grown-up middle-aged tech CEO with an oversized head, messy brown hair, wrinkles, stubble, wide unblinking eyes, eerie smile and a gray sweater, holding a joystick. "+STYLE, 1152, 1152)
edit("boss_s", "boss", "The monstrous mouth is now wide open sucking in bright yellow electricity, all server lights glowing yellow, the pilot laughing with arms raised.")

# ---- Props ----
gen("vacuum", "A round robot vacuum cleaner with gamer RGB rainbow light ring, angry cartoon eyes on the front facing right, small spinning brushes, sleek black, three-quarter view from slightly above. "+PROP)
gen("ram", "One single stick of gaming RAM memory standing upright vertically, glossy black heat spreader with bright rainbow RGB light bar along its edge, gold contacts at the bottom, cute sleepy smiling face, three-quarter view. "+STYLE)
gen("volt", "A glossy glowing yellow lightning bolt inside a round golden energy orb, game pickup icon, bright and juicy. "+PROP)
gen("plug", "An electric power plug being pulled out, cartoon hand in a yellow glove gripping a black power plug with short cable, game tool icon. "+PROP)
gen("keycap", "A single blank pink mechanical keyboard keycap, three-quarter view, glossy, no letters. "+PROP)
gen("coolant", "A single round icy cyan glowing water droplet ball with frost sparkles, glossy, game projectile. "+PROP)
gen("click", "A single glowing neon green round energy ball with a small white arrow cursor inside, glossy, game projectile. "+PROP)

# ---- Backgrounds ----
gen("board", "Top-down slightly angled view of a miniature world: a giant dark green computer motherboard as a lawn seen from above, clean and mostly empty in the center with subtle circuit traces. On the far left edge a cozy gamer desk area with a glowing gaming PC tower with RGB lights and a wooden floor. On the far right edge a construction site with dirt, orange traffic cones and gold fences. Along the top edge capacitors, chips and heat sinks in a row like a garden hedge. Modern stylized 3D cartoon mobile game background, soft lighting, vibrant, no characters, no text.", 1920, 1088, False)
gen("title", "Epic funny key art for a cartoon tower defense video game. On the left a brave team of cute living computer parts: a black and neon-green gaming mouse with a cannon mouth, a chubby silver CPU tower cooler, a smiling yellow glowing power supply and a graphics card with laser eyes, protecting a glowing rainbow RGB RAM stick. On the right a horde of greedy pale cartoon millionaires in pinstripe suits with monocles, gold hard hats and a gold bulldozer charging at them. Behind the horde a menacing data center with smoking chimneys under a purple dusk sky, on the left a cozy warm gamer room. The upper middle sky is empty space. High-end modern 3D cartoon render, vibrant, dramatic lighting, no text, no letters.", 1920, 1088, False)

def api(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())

def upload(path):
    b = uuid.uuid4().hex
    name = f"gvm_{path.name}"
    body = (f'--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode() + path.read_bytes() + f"\r\n--{b}--\r\n".encode()
    urllib.request.urlopen(urllib.request.Request(URL + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"}), timeout=60).read()
    return name

def workflow(name, seed):
    w, h, prompt, ref, cut = A[name]
    n = lambda c, **i: {"class_type": c, "inputs": i}
    g = {
        "unet": n("UNETLoader", unet_name="flux-2-klein-4b-fp8.safetensors", weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="flux2", device="default"),
        "vae": n("VAELoader", vae_name="flux2-vae.safetensors"),
        "pos": n("CLIPTextEncode", clip=["clip", 0], text=prompt),
        "lat": n("EmptyFlux2LatentImage", width=w, height=h, batch_size=1),
        "sig": n("Flux2Scheduler", steps=4 if ref else 6, width=w, height=h),
        "smp": n("KSamplerSelect", sampler_name="euler"),
        "noi": n("RandomNoise", noise_seed=seed),
    }
    cond = ["pos", 0]
    if ref:
        g["img"] = n("LoadImage", image=upload(OUT / f"{ref}.png"))
        g["enc"] = n("VAEEncode", pixels=["img", 0], vae=["vae", 0])
        g["rl"] = n("ReferenceLatent", conditioning=["pos", 0], latent=["enc", 0])
        cond = ["rl", 0]
    g["neg"] = n("ConditioningZeroOut", conditioning=cond)
    g["gui"] = n("CFGGuider", model=["unet", 0], positive=cond, negative=["neg", 0], cfg=1.0)
    g["run"] = n("SamplerCustomAdvanced", noise=["noi", 0], guider=["gui", 0], sampler=["smp", 0], sigmas=["sig", 0], latent_image=["lat", 0])
    g["dec"] = n("VAEDecode", samples=["run", 0], vae=["vae", 0])
    g["out"] = n("SaveImage", images=["dec", 0], filename_prefix="gvm/" + name)
    if cut:
        g["bgm"] = n("LoadBackgroundRemovalModel", bg_removal_name="birefnet.safetensors")
        g["rem"] = n("RemoveBackground", bg_removal_model=["bgm", 0], image=["dec", 0])
        g["m2i"] = n("MaskToImage", mask=["rem", 0])
        g["outm"] = n("SaveImage", images=["m2i", 0], filename_prefix="gvm/" + name + "_mask")
    return g

def make(name, seed):
    t = time.time()
    pid = api("/prompt", {"prompt": workflow(name, seed)})["prompt_id"]
    while True:
        h = api("/history/" + pid).get(pid)
        if h and h["status"]["status_str"] == "error": raise SystemExit(json.dumps(h["status"])[:3000])
        if h and h["outputs"]: break
        time.sleep(0.4)
    for node, suffix in (("out", ""), ("outm", "_mask")):
        if node in h["outputs"]:
            i = h["outputs"][node]["images"][0]
            (OUT / f"{name}{suffix}.png").write_bytes(urllib.request.urlopen(URL + "/view?" + urllib.parse.urlencode(i)).read())
    print(f"{name} {time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    args = sys.argv[1:]
    seed = 7
    if "--seed" in args: i = args.index("--seed"); seed = int(args[i+1]); del args[i:i+2]
    for name in (args or [n for n in A if not (OUT / f"{n}.png").exists()]): make(name, seed)

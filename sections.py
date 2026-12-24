"""Everything that is not electronics: tools, stationery, toys, baby, beauty, kitchen, sports, bags, car.

kind_ext(title, category, section) -> a product type, or "" if it does not belong on the site.
"section" is what a specialist shop mainly sells (stores.py); it is used only when the words say nothing clear.
Left out on purpose: furniture and decor, clothes and shoes, watches and jewellery, food and cleaning products, medicines, pets, plants.
"""
import re

OUT = re.compile(
    r"gift ?cards?|e-?card|\bvouchers?\b|\bfurniture\b|\bsofas?\b|armchair|\bcarpets?\b|\brugs?\b|curtain|\bcushions?\b(?!.*(?:foundation|grip|powder|compact))|pillow|bed ?sheet|\bduvet|\bquilt|comforter|\bmattress|\btowels?\b|bath ?robe|"
    r"\bt-?shirts?\b|\bshirts?\b|hoodie|sweat ?(?:shirt|pant)|\bpants\b|trousers|\bjeans\b|\bleggings?\b|\bdress(?:es)?\b(?! up)|\bskirt|pajama|pyjama|\bsocks?\b|underwear|\bbras?\b|lingerie|\bbikini|burkini|swim ?(?:wear|suit|short)|modest|"
    r"\bclothe?s\b|clothing|apparel|\bjackets?\b|\bcoats?\b|\bshoes?\b|sneaker|\bboots?\b(?!.*(?:safety|car boot))|sandals?|slippers?|slides\b|crocs|flip ?flop|footwear|\bcaps?\b & hats|\bbeanie|\bscar(?:f|ves)\b|\bbodysuit|\bromper|\bonesie|baby ?grow|slipstop|"
    r"jewel|necklace|earrings?\b|bracelet|\banklet|\bwatch(?:es)?\b|\bclocks?\b|sun ?glasses|eye ?glasses|contact lens|\bwallets?\b|\bbelts?\b(?!.*(?:sand|weight|lifting|tool|drive|car|seat|v-belt))|"
    r"home ?decor|\bdecor\b|decoration|candle|incense|bakhoor|diffuser|air freshener|\bvases?\b|artificial (?:flower|plant|bamboo|tree)|photo frame|picture frame|\bposters?\b|wall ?art|balloon|party suppl|birthday|costume|"
    r"\bpets?\b|\bcats? (?:food|litter|toy)|\bdogs? (?:food|collar|toy|leash)|\bfood\b(?!.*(?:contain|storage|process|jar|flask|warmer|safe|set|maker|toy|play|scale|grade|tong|cutter|chopper|clip|bag|box))|chocolate|\bcandy\b|\bcoffee beans?\b|\bspices?\b(?!.*(?:rack|jar|grinder))|"
    r"detergent|cleaning (?:material|suppl)|bleach|disinfect|dish ?wash(?:ing)? liquid|insecticid|pesticid|fertili[sz]er|\bseeds?\b|"
    r"condom|eye ?drops?|eye lubricat|nasal spray|lubricant gel|intimate|pregnan|\bsyringe|catheter|\bmedicin|(?:forehead|ear|digital|infrared|fever|clinical|body) thermometer|antibiotic|paracetamol|ibuprofen|nicotine|\bvapes?\b|shisha|hookah|cigar|lighter\b|ammunition|\bair ?gun\b(?!.*(?:heat|spray|blow))|pepper spray|taser|"
    r"أثاث|كنب|سجاد|ستائر|وسادة|مخدة|مفرش|لحاف|منشفة|قميص|بنطلون|فستان|حذاء|أحذية|جوارب|عقد\b|سوار(?! ساعة)|ساعة حائط|ساعة يد|نظارة شمسية|محفظة|شمعة|بخور|معطر جو|زهرية|منظف|معقم|مبيد|سماد|بذور|طعام (?:قطط|كلاب)|قطط|كلاب", re.I)
# these words in a shop's category or title beat OUT
KEEP = re.compile(r"safety (?:shoe|boot)|doll|barbie|playmobil|lego|toy|puzzle|dress ?up|pretend|nail polish|\bperfume|eau de|\bedp\b|\bedt\b|face paint|watch (?:tool|repair)", re.I)

X = [  # (type, section, pattern) the first match wins; the category is read before the title
 ("carseat", "Baby", r"car ?seats?\b(?!.*(?:protector|organi[sz]er|cover))|booster seat|isofix|كرسي سيارة"),
 ("stroller", "Baby", r"\bstrollers?\b|pushchair|\bpram\b|travel system|عربة أطفال|عرباية أطفال"),
 ("diaper", "Baby", r"\bdiapers?\b|\bnapp(?:y|ies)\b|baby wipes|wet wipes|changing (?:mat|pad)|حفاض|فوط أطفال"),
 ("feeding", "Baby", r"baby bottles?|feeding|\bsoothers?\b|pacifier|teether|\bteats?\b|sippy|breast ?(?:pump|pad|milk)|nursing|bottle (?:warmer|steril)|steriliz|sterilis|\bbibs?\b|weaning|high ?chairs?|learning cup|training cup|straw cup|رضاعة|لهاية|رضّاعة"),
 ("babygear", "Baby", r"baby (?:gym|walker|carrier|monitor|bath|care|nails?|bed|cot|swing|bouncer|safety|chair|tub|gear)|\bwalkers?\b(?=.*baby)|bed safety|safety gate|bouncer|\bcribs?\b|\bcots?\b|play ?pen|bassinet|baby carrier|potty|bath seat|infant"),
 ("baby", "Baby", r"baby (?:shampoo|lotion|oil|cream|powder|wash|bath)|\bbaby (?:suppl|accessor|product)"),
 ("lego", "Toys & games", r"\blego\b|\bduplo\b|ليغو"),
 ("doll", "Toys & games", r"\bdolls?\b|\bbarbie|our generation|l\.?o\.?l\.? surprise|doll ?house|دمية|دمى|باربي"),
 ("boardgame", "Toys & games", r"board games?|card games?|\bpuzzles?\b|jigsaw|monopoly|\buno\b|\bchess\b|scrabble|rubik|\bjenga\b|بازل|أحجية|شطرنج|family game"),
 ("toycar", "Toys & games", r"hot ?wheels|die-?cast|\br/?c\b(?=.*(?:car|truck|1:|drift|buggy|drone|boat))|remote control(?:led)? (?:car|vehicle|toy)|toy (?:car|vehicle|truck)s?|\brastar\b|vehicles? (?:cars|remote|die)|vehicles >|race ?track|train set|matchbox"),
 ("blocks", "Toys & games", r"building (?:block|brick|set|toy)s?|\bblocks\b|magnetic tiles|construction toys?|sluban|\bmagna-?tiles|meccano|مكعبات(?! (?:ال)?ثلج)"),
 ("plush", "Toys & games", r"\bplush|soft toys?|stuffed (?:animal|toy)|squishmallow|teddy"),
 ("craft", "Toys & games", r"play-?doh|\bslime\b|kinetic sand|craft kits?|sticker (?:book|activity)|\bdough\b(?!.{0,3}(?:mixer|maker|knead))|diamond painting|fuse beads|sand art|art & craft toys|loom band|صلصال|معجون أطفال"),
 ("outdoortoy", "Toys & games", r"nerf|foam dart|water gun|\bx-?shot\b|bubble (?:gun|machine|wand)|ride-?on|tricycle|\btrikes?\b|balance bike|trampoline|\bslide\b.*kids|sand toys|\bkites?\b|inflatable|kids.? pool|\bintex\b|\bbestway\b"),
 ("toy", "Toys & games", r"\btoys?\b|action figures?|play ?sets?|pretend play|role play|\bfigurines?\b|collectibles?|funko|playmobil|beyblade|hot ?item toy|sensory|montessori|learning toys?|fidget|squishy|musical toy|ألعاب أطفال|لعبة|العاب"),
 ("calculator", "Stationery & school", r"calculators?\b|آلة حاسبة|حاسبة"),
 ("pencilcase", "Stationery & school", r"pencil (?:case|bag|pouch|box)|pouches & pencil|مقلمة"),
 ("lunchbox", "Kitchen & dining", r"lunch ?(?:box|bag|jar|set)|bento|snack box|صندوق طعام"),
 ("backpack", "Bags & luggage", r"backpacks?(?! ?(?:blower|sprayer|vacuum|leaf))|school ?bags?|\brucksack|back pack|حقيبة (?:ظهر|مدرسية)|شنطة مدرسة"),
 ("luggage", "Bags & luggage", r"luggage|suitcase|trolley (?:bag|case|set)|travel bag|duffe?l|carry-?on|حقيبة سفر|شنطة سفر"),
 ("bag", "Bags & luggage", r"laptop (?:bag|sleeve|backpack)|waist bag|cross ?body|tote bag|shoulder bag|messenger bag|hand ?bags?|sports? bag|gym bag|belt bag|\bfanny"),
 ("toolbox", "Tools & hardware", r"tool ?(?:box|bag|case|chest|trolley|cabinet|storage|organi[sz]er|belt)|screw boxes|صندوق عدة|شنطة عدة"),
 ("drill", "Tools & hardware", r"(?:impact |hammer |cordless |rotary |electric |sds |brushless |demolition )+(?:drill|driver|hammer|wrench)|drill ?driver|\bdrills?\b(?!.*(?:bits?\b|set of|chuck|stand|bit set))|rotary hammer|demolition|درل|دريل|هيلتي"),
 ("powertool", "Tools & hardware", r"angle grinder|\bgrinders?\b(?!.*(?:disc|wheel|coffee|meat|spice|pepper|salt))|circular saw(?! blade)|jig ?saw(?! blade)|mit(?:er|re) saw|reciprocating saw(?! blade)|chain ?saw|\bsanders?\b|\bplaner\b|\brouter\b(?=.*(?:wood|trim))|heat gun|glue gun|nail(?:er| gun)|multi-?tool|power tools?|cordless tools?|polisher|rotary tool|صاروخ|منشار كهرب|جلخ"),
 ("bits", "Tools & hardware", r"drill bits?|\bbits? set|(?:saw|cutting|grinding|flap|sanding|diamond) (?:blade|disc|disk|wheel)s?|hole saw|core drill|core bit|\bsds\b|\bchisel|\bauger|sand ?paper|abrasive|tool accessories|ريشة|ريش|صينية قص|أقراص|ورق حف"),
 ("airtool", "Tools & hardware", r"air compressor|compressors?\b|air (?:tool|hose|gun|ratchet|impact)|pneumatic|spray gun|كمبريسر|ضاغط هواء"),
 ("welding", "Tools & hardware", r"weld(?:ing|er)|solder|لحام"),
 ("pressurewasher", "Tools & hardware", r"pressure washer|washer pump|car wash(?! ?(?:shampoo|soap|sponge))|high pressure clean|مضخة غسيل|غسيل ضغط|غسالة ضغط"),
 ("generator", "Tools & hardware", r"generators?\b(?!.*steam)|مولد"),
 ("pump", "Tools & hardware", r"water pumps?|submersible|\bpumps?\b(?!.*(?:breast|soap|bike|bicycle|ball|tire|tyre|lotion|foot|push))|مضخة"),
 ("measure", "Tools & hardware", r"measuring (?:tool|tape|wheel|instrument)|tape measure|laser (?:level|distance|measure)|spirit level|caliper|multimeter|clamp meter|\btester\b|micrometer|anemometer|thermometer(?=.*(?:infrared|industrial))|متر قياس|ميزان ليزر|جهاز فحص|أجهزة القياس|اجهزة القياس"),
 ("garden", "Tools & hardware", r"garden|lawn|hedge|pruner|pruning|\bhoses?\b|irrigation|sprinkler|leaf blower|brush cutter|grass|\bshovels?\b|\bspades?\b|\brakes?\b|زراع|حديقة|بربيش|برابيش"),
 ("grill", "Sports & outdoors", r"\bbbq\b|barbecue|outdoor grills?|charcoal grill|منقل"),
 ("paint", "Tools & hardware", r"paint (?:brush|roller|spray|tray|mixer)|\bspray paint|wall paint|primer(?=.*(?:metal|wall|wood))|adhesives?|sealants?|silicone (?:sealant|gun|tube)|\bepoxy|wood glue|super glue|construction glue|دهان|لاصق|سيليكون|غراء"),
 ("plumbing", "Tools & hardware", r"plumb|faucet|\btaps?\b(?=.*(?:kitchen|basin|sink|bath|water))|\bmixer tap|shower|\bpipes?\b(?!.*(?:cutter|wrench))|\bvalves?\b|toilet|\bsinks?\b|bathroom|صحية|خلاط مغسلة|حنفية|شطاف|محبس"),
 ("electrical", "Tools & hardware", r"circuit break|\bswitch(?:es)? (?:and|&) socket|wall sockets?|spot ?lights?|down ?lights?|flood ?lights?|led (?:lamp|bulb|light|strip|tube|panel)|\bbulbs?\b|\blamps?\b|lighting|flash ?light|\btorch\b|head ?lamp|cable reel|extension (?:cord|cable|reel)|electrical|cable ties?|\bbatter(?:y|ies)\b|إنارة|لمبة|كشاف|كهربائيات|قاطع"),
 ("safety", "Tools & hardware", r"safety|work ?gloves|\bgloves\b(?=.*(?:work|nitrile|latex|leather|cut|weld))|\bhelmets?\b(?=.*(?:safety|work))|goggles(?=.*(?:safety|work))|respirator|fire exting|first aid|high ?vis|coverall|ear ?muff|السلامة العامة|سلامة|كفوف عمل"),
 ("lock", "Tools & hardware", r"pad ?locks?|door (?:lock|handle|closer|hardware)|\blocks?\b(?=.*(?:door|cylinder|steel|brass|security))|\bhinges?\b|\bsafes?\b box|قفل|أقفال|مسكة باب"),
 ("ladder", "Tools & hardware", r"\bladders?\b|scaffold|سلم (?:ألمنيوم|المنيوم|حديد)"),
 ("handtool", "Tools & hardware", r"hand ?tools?|screw ?drivers?|\bpliers?\b|wrench(?:es)?|\bspanners?\b|\bhammers?\b|\bsockets?\b(?=.*(?:set|impact|drive|mm|inch|wrench))|ratchet|\ballen\b|hex key|\bclamps?\b|\bvises?\b|\bvice\b|hand saw|hack ?saw|\bstaplers?\b(?=.*(?:heavy|gun|tacker|wood))|\bcrowbar|\btool ?(?:set|kit)s?|utility kni|\bcutters?\b(?=.*(?:pipe|bolt|cable|tile|glass))|pipe wrench|trowel|\baxes?\b|\bpuller|workshop|jack\b(?=.*(?:ton|hydraulic|floor))|hoist|\bwinch|مفك|مفكات|زرادية|شاكوش|مطرقة|مفتاح|كماشة|عدد يدوية|طقم عدة|منشار|مالج|مقص"),
 ("notebook", "Stationery & school", r"notebooks?\b(?!.*(?:core|ryzen|laptop|ssd))|exercise book|copy ?book|sketch ?(?:book|pad)|note ?pads?|\bplanners?\b|\bagenda|diary|\bjournals?\b|sticky notes?|post-?it|\bpaper\b(?!.*(?:towel|toilet|cup|plate|baking))|cardstock|card ?board|scrapbook|دفتر|دفاتر|ورق|كرتون ملون"),
 ("writing", "Stationery & school", r"\bpens?\b(?! drive)|\bpencils?\b|\bmarkers?\b|highlighter(?!.*(?:face|liquid|powder|make|glow|contour|cosmet))|\bcrayons?\b|fine ?liner|gel pen|ball ?point|roller ?ball|writing instrument|\berasers?\b|sharpener|correction|قلم|أقلام|ممحاة|مبراة"),
 ("art", "Stationery & school", r"art suppl|acrylic|water ?colou?rs?|oil paints?|\bcanvas\b(?!.*(?:bag|shoe))|easel|paint ?brush(?:es)?|colou?rs & brushes|gouache|\btempera|\bpastels?\b(?=.*(?:oil|soft|set|colou?r))|calligraphy|\bclay\b|modell?ing|varnish|gilding|pigment(?=.*(?:art|paint))|\bpalettes?\b(?=.*(?:art|paint|knife))|angelus|ألوان (?:مائية|خشبية|زيتية|شمعية|أكريليك|اكريليك)|علبة ألوان|فرشاة رسم|أدوات رسم"),
 ("office", "Stationery & school", r"\bstaple(?:r|s)?\b|\bhole punch|\bbinders?\b|\bfolders?\b|\bfiles?\b(?=.*(?:box|clear|plastic|lever|arch|holder|a4))|\bscissors\b(?!.*(?:hair|kitchen|nail|baby))|\bglue\b|\btapes?\b(?!.*(?:measure|kinesi))|white ?board|\brulers?\b|geometry|compass(?: set)?|paper ?clips?|binder clip|push ?pins?|laminat|shredder|label(?:s|ler)?\b|envelope|stamp|desk organi|clip ?board|office|stationer|school suppl|كباسة|مقص|لاصق شفاف|مسطرة|قرطاسية|ملف"),
 ("book", "Toys & games", r"colou?ring (?:book|&)|activity books?|sticker book"),
 ("perfume", "Perfume & beauty", r"\bperfumes?\b|eau de (?:parfum|toilette|cologne)|\bedp\b|\bedt\b|cologne|\bfragrance|body (?:mist|splash)|hair mist|عطر|عطور"),
 ("nails", "Perfume & beauty", r"nail (?:polish|lacquer|care|file|art|enamel|treatment|gel)|manicure|طلاء أظافر|مناكير"),
 ("makeup", "Perfume & beauty", r"make-?up(?!.*remover)|cosmetics|lip(?:stick| ?gloss| ?liner| ?balm| ?tint| oil| crayon)|^lips?$|foundation|concealer|mascara|eye ?(?:liner|shadow|brow)|eyes & brows|\bblush(?:er)?\b|bronzer|contour|highlighter|\bcompact powder|loose powder|face powder|setting (?:spray|powder)|\blashes\b|eyelash|brushes & sponges|beauty blender|bb cream|cc cream|kohl|kajal|أحمر شفاه|ماسكارا|كونسيلر|كريم أساس|مكياج"),
 ("sun", "Perfume & beauty", r"sun ?(?:screen|block|protection|care)|\bspf ?\d|after ?sun|tanning|واقي شمس"),
 ("oral", "Perfume & beauty", r"tooth ?(?:paste|brush)|mouth ?wash|dental|whiten(?:ing)? strips?|whitestrips|floss|\boral\b|معجون أسنان|فرشاة أسنان"),
 ("haircare", "Perfume & beauty", r"shampoo|(?<!air )(?<!air-)conditioner(?!s? ?(?:split|unit|\d))|hair[- ](?:care|mask|oil|serum|colou?r|dye|treatment|spray|cream|gel|wax|tonic|styling|loss|lotion|vitamin|food)|leave-?in|anti-?dandruff|hair ?brush|\bcombs?\b|keratin|شامبو|بلسم|صبغة شعر|زيت شعر"),
 ("supplement", "Perfume & beauty", r"vitamins?\b(?=.*(?:tablet|capsule|gumm|softgel|suppl|iu\b|mg\b|drops|effervescent))|supplement|omega ?3|multi-?vitamin|collagen (?:peptide|powder|drink|tablet)|probiotic|\bwhey\b|creatine|protein powder|mass gainer|pre-?workout|\bbcaa|مكمل|فيتامين"),
 ("skincare", "Perfume & beauty", r"skin ?care|\bserums?\b|moisturi[sz]|cleans(?:er|ing)|\btoner\b|face (?:mask|wash|cream|scrub|mist|oil|care)|sheet mask|eye (?:cream|contour|patch)|exfoliat|peeling|anti-?(?:aging|ageing|wrinkle)|micellar|retinol|hyaluron|niacinamide|acne|(?<!ice )(?<!ice-)\bcreams?\b(?!.*(?:maker|machine|whip|shav|colou?r|beige|white|mat\b))|\bessence\b|make-?up remover|day cream|night cream|سيروم|غسول|تونر|مرطب|(?<!آيس )(?<!ايس )كريم(?! أساس)(?!ي|ا)"),
 ("bodycare", "Perfume & beauty", r"body (?:lotion|butter|wash|scrub|care|cream|milk|oil|spray)|shower gel|bath (?:&|bomb|salt|foam|soap)|\bsoaps?\b|deodorant|anti-?perspirant|hand (?:cream|wash|soap)|foot (?:cream|care)|roll-?on|hair removal|\bwax(?:ing)?\b(?=.*(?:strip|hair|body|depil))|razor|(?<!فو)(?<!ڤو)(?<!فول)لوشن|مزيل عرق|صابون|جل استحمام"),
 ("treadmill", "Sports & outdoors", r"treadmills?|exercise bike|spin(?:ning)? bike|elliptical|cross ?trainer|rowing machine|stepper|home ?gym|smith machine|cable machine|جهاز (?:مشي|جري)|تردميل"),
 ("weights", "Sports & outdoors", r"dumb ?bells?|bar ?bells?|kettle ?bells?|weight (?:plate|bench|rack|lifting|glove)|weightlifting|\bbench(?:es)?\b(?=.*(?:weight|press|gym|adjust))|دمبل|أوزان (?:حديد|رياضية)|اوزان الحديد"),
 ("bike", "Sports & outdoors", r"bicycles?|\bbikes?\b|bmx|e-?scooter|electric scooter|\bscooters?\b|skate ?board|roller ?(?:skate|blade)|hover ?board|دراجة|سكوتر|بسكليت"),
 ("ball", "Sports & outdoors", r"foot ?ball|soccer|basket ?ball|volley ?ball|tennis|padel|badminton|squash racket|ping ?pong|hand ?ball|rugby|goalkeeper|shin guard|(?<!\w)كرة (?:قدم|سلة|طائرة|تنس)"),
 ("swim", "Sports & outdoors", r"swim|goggles?|snorkel|diving|\bpools?\b|سباحة|مسبح"),
 ("camping", "Sports & outdoors", r"camping|\btents?\b|sleeping bag|hiking|cooler box|ice ?box|folding chair|fishing|تخييم|خيمة"),
 ("fitness", "Sports & outdoors", r"fitness|\byoga\b|resistance band|jump(?:ing)? rope|skipping rope|\bgym\b|push-?up|pull-?up|\bab (?:roller|wheel)|foam roller|boxing|punching|\bmma\b|martial|aerobic|exercise|massage(?=.*(?:gun|ball|roller|mini))|wrist support|knee (?:support|brace)|معدات رياضية|أجهزة رياضية|ملاكمة|لياقة"),
 ("bottle", "Kitchen & dining", r"water bottles?|\bbottles?\b(?=.*(?:stainless|steel|insulat|sport|hydro|vacuum|ml))|tumblers?|thermos|\bflasks?\b|thermal mug|travel mug|hydro ?flask|contigo|stanley (?:quencher|cup)|مطرة|ترمس|حافظات حرارة"),
 ("cookware", "Kitchen & dining", r"cook ?ware|frying pan|fry ?pan|\bpans?\b|sauce ?pan|stew ?pot|stock ?pot|\bpots?\b(?!.*(?:plant|flower|melt))|casserole|\bwok\b|dutch oven|pressure cooker|\bgrill pan|skillet|مقلاة|طنجرة|طناجر"),
 ("bakeware", "Kitchen & dining", r"bake ?ware|baking|cake (?:tin|mold|mould|pan|stand)|oven dish|muffin|cookie cutter|rolling pin|صينية"),
 ("knife", "Kitchen & dining", r"kni(?:fe|ves)\b(?!.*(?:utility|craft))|cutlery|flatware|\bforks?\b|\bspoons?\b|سكين|سكاكين|ملاعق"),
 ("tableware", "Kitchen & dining", r"table ?ware|dinner ?(?:set|ware)|\bplates?\b(?!.*(?:weight|number|license))|\bbowls?\b|\bmugs?\b|\bcups?\b(?!.*holder)|glassware|\bglasses\b|wine glass|tea ?(?:pot|set)|serving|\btrays?\b|\bjugs?\b|\bpitcher|\bdining\b|صحون|كاسات|أكواب|طقم سفرة"),
 ("foodstore", "Kitchen & dining", r"food (?:container|storage|jar)|storage (?:jar|container)s?|air ?tight|canister|tupperware|\bjars?\b|علب حفظ|مرطبان"),
 ("kitchentool", "Kitchen & dining", r"kitchen|utensil|\bpeeler|\bgrater|\bwhisk|spatula|\bladle|chopping board|cutting board|can opener|colander|strainer|\btongs\b|salt (?:&|and) pepper|pepper mill|ice (?:tray|cube)|house ?ware|أدوات مطبخ|مبشرة|مصفاة"),
 ("caracc", "Car accessories", r"\bcar (?:care|accessor|wash|polish|wax|mat|cover|vacuum|shampoo|organi[sz]er|emergency|jump|battery|seat|cleaning|perfume|holder|repair)|jump ?starter|tire inflator|tyre inflator|jumper cable|tow rope|wiper|engine oil|motor oil|\btires?\b|\btyres?\b|automotive|dash ?cam|سيارة|سيارات|إطارات"),
]
X = [(k, s, re.compile(p, re.I)) for k, s, p in X]
SECTION = {k: s for k, s, _ in X}
# 3D printing has shops of its own; elsewhere the title must clearly say so ("LED filament bulb" and "filament tape" do not)
SECTION.update({"printer3d": "3D printing", "filament3d": "3D printing", "part3d": "3D printing"})
D3 = re.compile(r"\b3d[ -]?print(?:er|ing (?:filament|material|resin))\b|\b(?:fdm|sla|resin) 3d\b|\b(?:pla|petg|abs|tpu)\+?\b.{0,25}filament|filament.{0,25}\b(?:pla|petg|abs|tpu)\b|ankermake|bambu ?lab|creality|anycubic|طابعة ثلاثية|طابعات ثلاثية|فيلامنت", re.I)
NOT_D3 = re.compile(r"bulb|\blamp|toothbrush|bottle|dispenser|\bbook\b|design thinking|strapping|stand for|printed\b|puzzle|curved|screen|واقي", re.I)
MATERIAL = re.compile(r"filament|\bresin\b(?!.*printer)|\bpla\b|\bpetg\b|\babs\b|\btpu\b|\basa\b|\bpa6|nylon|\bpva\b|\bpaht|\bpet-?cf|\bcpe\b|\btpe\b|timberfill|materials?\b|فيلامنت", re.I)
PRINTER = re.compile(r"printer|scanner|combo|طابعة|طابعات", re.I)


MODEL = re.compile(r"\bsaturn \d|neptune \d|jupiter|\bmars \d|photon (?:mono )?(?:m\d|d2)|\bmono (?:m?\d)|sonic (?:mini|mighty)|\b(?:a1|p1s|p2s|h2[dcs]|x2d|x1c?)\b|orange ?storm|\bnbee\b|\bender|\bhalot|centauri", re.I)
SPARE = re.compile(r"\bfor\b|\blcd\b|\bvat\b|platform|board\b|\bfilm\b|plates?\b|screen|\bkit\b|\bams\b", re.I)


def tidy_3d(t):
    """The shops write the same printer differently: "Bambu A1mini", "Bambulab P2S", "Orange Storm", "Mono M7 Pro"."""
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\bbambu ?lab(?=h?\d|\b)|\bbambu\b", "Bambu Lab", t, flags=re.I)
    t = re.sub(r"Bambu Lab(?=\w)", "Bambu Lab ", t)
    t = re.sub(r"\bA1mini\b", "A1 mini", t, flags=re.I)
    t = re.sub(r"\borange ?storm\b", "OrangeStorm", t, flags=re.I)
    t = re.sub(r"^(?:anycubic )?(?:photon )?mono(?= m?\d)", "Anycubic Photon Mono", t, flags=re.I)
    return re.sub(r"\((\d+k)\)", r"\1", t, flags=re.I)


def three_d(title, cat, price, shop):
    """Type inside the 3D printing section, or "" if it is something else. shop = the store sells only this."""
    if not shop and (NOT_D3.search(title) or not D3.search(title)):
        return ""
    if re.search(r"hot ?end|extruder|wheel|nozzle|throat|\bvat\b|\bgear|bearing|pulley|cutter|detector|tool ?kit|heat ?bed", title, re.I):
        return "part3d"
    if shop and re.search(r"\bresin\b|filament", title, re.I) and not re.search(r"printer(?! (?:resin|filament))|\bfor\b", title, re.I):
        return "filament3d"
    if MATERIAL.search(title) and price < 150 or shop and re.search(r"material|filament|resin", cat, re.I) and "printer" not in cat.lower():
        return "filament3d"
    if shop and re.search(r"cubroid", title, re.I):
        return "toy"
    if shop and price >= 150 and MODEL.search(title) and not SPARE.search(title):
        return "printer3d"
    if price >= 90 and (PRINTER.search(title) and not re.search(r"\bfor\b", title, re.I) or re.search(r"printer|scanner|laser.machine", cat, re.I)):
        return "printer3d"
    return "part3d"


OTHER = {"tools": ("hardware", "Tools & hardware"), "stationery": ("stationery", "Stationery & school"), "toys": ("toy", "Toys & games"),
         "beauty": ("beautycare", "Perfume & beauty"), "sports": ("sport", "Sports & outdoors"), "kitchen": ("kitchentool", "Kitchen & dining")}
SECTION.update({k: s for k, s in OTHER.values()})
# what a specialist shop's words usually mean: "tape" at a hardware shop is not a school tape
HOME = {"tools": "Tools & hardware", "stationery": "Stationery & school", "toys": "Toys & games", "beauty": "Perfume & beauty", "sports": "Sports & outdoors", "kitchen": "Kitchen & dining"}
# shop labels that say nothing about the product
NOISE = re.compile(r"best ?sellers?|special offers?|white november[^,]*|\bbf ?\d\d\b|discount-ok|bashiti(?: \w+)?|amman hardware|jabalico|\bbrands?_\w+|new arrivals?|\bsale\b|offers?[- ]?\d*|apply-discount|hot-item|abdeen[^,]*|product$|toys 834", re.I)


BABY = re.compile(r"\b(?:chicco|tommee ?tippee|avent|babyjem|dr\.? ?brown|farlin|suavinex|nuby|pigeon|canpol|skip ?hop|baby cambrass)\b", re.I)


def kind_ext(title, cat, section=""):
    cat = NOISE.sub(" ", (cat or "").replace("&amp;", "&").replace("-", " ").replace(" amp ", " & "))
    both = f"{cat} | {title}"
    if OUT.search(both) and not KEEP.search(both):
        return ""
    rules = X
    if section in HOME:  # its own section first, then the others
        rules = [x for x in X if x[1] == HOME[section]] + [x for x in X if x[1] != HOME[section] and not (section == "tools" and x[1] in ("Stationery & school", "Toys & games", "Perfume & beauty"))]
    # a clear title beats a vague category, a clear category beats a title that mentions many things
    hits = [next((x for x in rules if x[2].search(t)), None) for t in (cat, title)]
    if hits[0] and hits[1]:
        return hits[1][0] if hits[1][1] == hits[0][1] else hits[0][0]
    hit = hits[0] or hits[1]
    if not hit and BABY.search(title):
        return "babygear"
    return hit[0] if hit else OTHER[section][0] if section in OTHER else ""


HOME_KINDS = {"robotvac", "vacuum", "washdry", "dishwasher", "washer", "dryer", "fridge", "microwave", "airfryer", "hood", "hob", "cooker", "oven", "multicooker", "coffee", "kettle",
              "blender", "mixer", "foodproc", "juicer", "toaster", "iron", "heater", "ac", "fan", "air", "water"}
SMALL = {"powerstation", "powerbank", "charger", "cable", "adapter", "speaker", "headphones", "earbuds", "security", "camera", "network", "printer", "keyboard", "mouse", "smarthome"}
# electronics that a specialist shop may really sell; anything else there is a wrong guess ("pen", "case", "phone" in a toy shop)
ALSO = {"tools": HOME_KINDS | SMALL | {"hairdryer", "shaver"}, "kitchen": HOME_KINDS, "beauty": {"hairdryer", "shaver", "iron", "air"}, "stationery": SMALL, "toys": set(), "sports": set()}
TOOL_BRAND = re.compile(r"\b(?:total|jadever|ingco|workpro|crown|emtop|makita|de ?walt|milwaukee|stanley|decakila|wadfow|ronix|einhell|tolsen|yato|\d{2} ?v)\b", re.I)
SOFT = {"Toys & games", "Baby"}
CARE = {"perfume", "nails", "makeup", "sun", "oral", "haircare", "supplement", "skincare", "bodycare"}


def decide(title, cat, section, electronics):
    """electronics = what match.py's own rules say ("" if nothing). Returns the final type."""
    x = kind_ext(title, cat, section)
    if section:
        if electronics in ALSO[section] and not (section == "tools" and TOOL_BRAND.search(title) and electronics not in HOME_KINDS | {"hairdryer", "shaver"}) and not (section == "stationery" and not re.search("electronic", cat or "", re.I)):
            return electronics
        return x
    if not electronics:
        return x
    by_cat = kind_ext("", cat)
    if by_cat and (SECTION[by_cat] in SOFT or by_cat in CARE) and electronics not in ("hairdryer", "shaver", "iron", "console", "controller"):
        return by_cat
    return electronics


# ---------- Perfume and beauty: off since 24 Dec 2026 (not our segment) ----------
# Shops of perfume and make-up are "off" in stores.py. The other shops sell some too: those products are left out,
# but not what only looks like beauty by a word ("Cream" chair, "Blush" MacBook) or runs on electricity (hair dryers, IPL, electric toothbrushes).
BEAUTY = "Perfume & beauty"
_B = [x for x in X if x[1] == BEAUTY]
_NOT_B = [x for x in X if x[1] != BEAUTY]
HAIR_TOOL = re.compile(r"\bdyson\b|straight(?:e?n|ning)|hair ?dryer|styler|hair curl|\bair ?brush|hot air|heated|rotating|volume ?brush|hair styling tool|forte pro|air ?gliss|air ?glam|blow dryer|hair brush.*\d{3,4} ?w\b|مجفف|مصفف|فرشاة تصفيف", re.I)
CARE_TOOL = re.compile(r"silk[- .]?.{0,2}(?:epil|pil|expert)|hair removal,? (?:device|\d)|long.lasting hair removal|laser hair|\bipl\b|epilator|(?:electric|sonic|rechargeable) (?:kids'? )?tooth ?brush|water flosser|oral-?b (?:io|pro|vitality)|"
                       r"(?:manicure|pedicure|nail file).*(?:device|heads|\bmp ?\d\d)|فرشاة أسنان كهربائية|إزالة الشعر", re.I)
INK = re.compile(r"laser ?jet|cartridge|خرطوش|خراطيش|طابع", re.I)


def no_beauty(kind, title, cat, electronics):
    """The type of a product that the rules above call beauty, or "" when it really is."""
    if SECTION.get(kind) != BEAUTY:
        return kind
    both = f"{cat} | {title}"
    if re.search(r"\bmacbook\b", title, re.I):
        return "case" if re.search(r"\bcase\b|cover|sleeve|\bbag\b", title, re.I) else "laptop"
    if re.search(r"\bhuawei (?:nova|pura|mate)|galaxy [sazm]\d|\biphone \d", title, re.I) and electronics in ("", "phone"):
        return "phone" if re.search(r"\d ?gb\b", title, re.I) else ""
    if HAIR_TOOL.search(title) and not re.search(r"spray|cream|serum|shampoo|lotion|make-?up|tanning|\d ?ml\b|mask|protect", title, re.I):
        return "hairdryer"
    if kind == "haircare" and re.search(r"\d ?-?w(?:att)?s?\b|\d{3}(?: ?-\d{3})? ?°|cordless iron|curler|volumi[sz]er|sta?r?aigh?t?e?ne?r|flip dryer|in-1 styling", title, re.I) and not re.search(r"\d ?ml\b", title, re.I):
        return "hairdryer"
    if re.search(r"ترطيب (?:ال)?(?:هواء|جو)|جهاز ترطيب", title):
        return "air"
    if re.search(r"عصارة", title):
        return "juicer"
    if re.search(r"print, ?scan|copy ?/ ?print|laser ?jet|all-in-one.{0,40}(?:copy|print)", title, re.I):
        return "printer"
    if re.search(r"\bkaraca\b", title, re.I):
        return "kitchentool"
    if re.search(r"body groomer", title, re.I):
        return "shaver"
    if CARE_TOOL.search(title):
        return "shaver"
    if electronics == "printer":
        return "printer" if INK.search(both) else ""
    if electronics in HOME_KINDS - {"air", "hob", "cooker", "dryer", "iron"}:
        return electronics
    if cat and not any(x[2].search(cat) for x in _B):  # the shop itself files it elsewhere
        return next((x[0] for x in _NOT_B if x[2].search(cat)), "")
    return ""

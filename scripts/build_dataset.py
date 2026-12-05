import json
import os

os.makedirs("data", exist_ok=True)
items = []

# ==========================================
# 1. REASONING (100 prompts, 10 types x 10)
# ==========================================
idx = 1

# Type 1: Train/Bus Arrival Time (10)
time_cases = [
    ("Pune", "पुण्यातून", "Kolhapur", "कोल्हापूरला", 6, 30, 5, 15, "11:45 AM"),
    ("Mumbai", "मुंबईतून", "Pune", "पुण्याला", 7, 15, 3, 20, "10:35 AM"),
    ("Nashik", "नाशिकमधून", "Mumbai", "मुंबईला", 8, 10, 3, 40, "11:50 AM"),
    ("Nagpur", "नागपूरमधून", "Wardha", "वर्ध्याला", 9, 0, 1, 45, "10:45 AM"),
    ("Satara", "साताऱ्यातून", "Pune", "पुण्याला", 6, 20, 2, 35, "8:55 AM"),
    ("Solapur", "सोलापूरमधून", "Pune", "पुण्याला", 5, 30, 4, 20, "9:50 AM"),
    ("Sangli", "सांगलीतून", "Satara", "साताऱ्याला", 7, 40, 2, 15, "9:55 AM"),
    ("Thane", "ठाण्यातून", "Nashik", "नाशिकला", 8, 25, 3, 10, "11:35 AM"),
    ("Aurangabad", "औरंगाबादमधून", "Jalna", "जालन्याला", 9, 15, 1, 30, "10:45 AM"),
    ("Kolhapur", "कोल्हापूरमधून", "Sangli", "सांगलीला", 10, 5, 1, 25, "11:30 AM"),
]
for src_e, src_d, dst_e, dst_d, sh, sm, dh, dm, gt in time_cases:
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A train leaves {src_e} at {sh}:{sm:02d} AM and takes {dh} hours {dm} minutes to reach {dst_e}. What time does it arrive? Solve briefly and end with: Answer: <time>",
        "mr_dev": f"एक ट्रेन {src_d} सकाळी {sh}:{sm:02d} वाजता सुटते आणि {dst_d} पोहोचायला {dh} तास {dm} मिनिटे घेते. ती किती वाजता पोहोचेल? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <time>",
        "mr_mix": f"Ek train {src_e} madhun {sh}:{sm:02d} AM la nighali ani {dst_e} la pohochayla {dh} hours {dm} minutes ghete. Ti kiti vajta pohochel? Briefly solve kara ani end with: Answer: <time>",
        "ground_truth": gt
    })
    idx += 1

# Type 2: Shopkeeper Profit (10)
profit_cases = [
    (12, 40, 600, "notebooks", "वह्या"), (10, 50, 650, "pens", "पेन"),
    (15, 20, 420, "bottles", "बाटल्या"), (8, 75, 720, "bags", "बॅगा"),
    (20, 30, 750, "boxes", "बॉक्स"), (6, 90, 630, "shirts", "शर्ट"),
    (25, 16, 500, "cups", "कप"), (14, 25, 450, "books", "पुस्तके"),
    (9, 60, 640, "hats", "टोप्या"), (18, 35, 730, "toys", "खेळणी"),
]
for qty, cost, rev, item_e, item_d in profit_cases:
    gt = str(rev - qty * cost)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A shopkeeper buys {qty} {item_e} at {cost} rupees each and sells all of them for {rev} rupees. What is the total profit in rupees? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"एका दुकानदाराने {cost} रुपये दराने {qty} {item_d} विकत घेतल्या आणि त्या सर्व {rev} रुपयांना विकल्या. एकूण नफा किती रुपये झाला? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Eka shopkeeper ne {cost} rupees each pramane {qty} {item_e} ghetlya ani saglya {rev} rupees la viklya. Total profit kiti rupees jhala? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 3: Constant Speed Distance (10)
speed_cases = [
    (180, 3, 5), (120, 2, 4), (200, 4, 7), (150, 3, 6), (240, 4, 5),
    (90, 2, 5), (210, 3, 4), (160, 4, 6), (250, 5, 3), (140, 2, 3),
]
for d1, t1, t2 in speed_cases:
    gt = str((d1 // t1) * t2)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A bus travels {d1} km in {t1} hours at a constant speed. How many km will it travel in {t2} hours? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"एक बस स्थिर वेगाने {t1} तासांत {d1} किमी अंतर कापते. ती {t2} तासांत किती किमी अंतर कापेल? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Ek bus constant speed ne {t1} hours madhe {d1} km travel karte. Ti {t2} hours madhe kiti km travel karel? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 4: Percentage Discount (10)
disc_cases = [
    (800, 25), (600, 10), (1000, 20), (500, 30), (1200, 25),
    (400, 15), (900, 20), (1500, 10), (2000, 35), (700, 10),
]
for price, pct in disc_cases:
    gt = str(price - (price * pct) // 100)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A jacket costs {price} rupees. If there is a {pct}% discount, what is the final price in rupees? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"एका जॅकेटची किंमत {price} रुपये आहे. जर {pct}% सूट असेल, तर अंतिम किंमत किती रुपये होईल? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Eka jacket chi price {price} rupees ahe. Jar {pct}% discount asel, tar final price kiti rupees hoil? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 5: Shopping Change (10)
change_cases = [
    ("Meera", "मीरा", 5, 120, 1000), ("Amit", "अमित", 4, 80, 500),
    ("Sneha", "स्नेहा", 3, 150, 500), ("Rahul", "राहुल", 6, 90, 1000),
    ("Priya", "प्रिया", 2, 180, 500), ("Kiran", "किरण", 8, 60, 500),
    ("Neha", "नेहा", 5, 140, 1000), ("Rohan", "रोहन", 7, 50, 500),
    ("Pooja", "पूजा", 4, 110, 500), ("Vikram", "विक्रम", 6, 120, 1000),
]
for name_e, name_d, kg, rate, note in change_cases:
    gt = str(note - kg * rate)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"{name_e} buys {kg} kg of apples at {rate} rupees per kg and pays with a {note} rupee note. How much change is returned? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"{name_d} {rate} रुपये प्रति किलो दराने {kg} किलो सफरचंद विकत घेते आणि {note} रुपयांची नोट देते. किती रुपये परत मिळतील? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"{name_e} {rate} rupees per kg ne {kg} kg apples ghete ani {note} rupee chi note dete. Kiti rupees change parat milel? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 6: Rectangle Perimeter (10)
rect_cases = [(15, 8), (12, 5), (20, 10), (18, 7), (25, 15), (14, 6), (30, 12), (9, 4), (22, 8), (16, 9)]
for l, w in rect_cases:
    gt = str(2 * (l + w))
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A rectangular garden is {l} meters long and {w} meters wide. What is its perimeter in meters? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"एका आयताकृती बागेची लांबी {l} मीटर आणि रुंदी {w} मीटर आहे. तिची परिमिती किती मीटर आहे? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Eka rectangular garden chi length {l} meters ani width {w} meters ahe. Tyacha perimeter kiti meters ahe? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 7: Test Percentage Score (10)
pct_cases = [(45, 60), (36, 40), (42, 50), (64, 80), (18, 20), (21, 25), (30, 50), (72, 80), (27, 30), (54, 60)]
for got, tot in pct_cases:
    gt = f"{(got * 100) // tot}%"
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A student scores {got} out of {tot} marks on a test. What is the percentage score? Solve briefly and end with: Answer: <number>%",
        "mr_dev": f"एका विद्यार्थ्याने परीक्षेत {tot} पैकी {got} गुण मिळवले. त्याला किती टक्के गुण मिळाले? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>%",
        "mr_mix": f"Eka student la test madhe {tot} paiki {got} marks milale. Tyache percentage score kiti ahe? Briefly solve kara ani end with: Answer: <number>%",
        "ground_truth": gt
    })
    idx += 1

# Type 8: Equal Bill Split (10)
bill_cases = [(6, 900), (4, 640), (5, 750), (8, 1200), (3, 450), (7, 840), (5, 1100), (6, 720), (4, 960), (9, 1080)]
for friends, bill in bill_cases:
    gt = str(bill // friends)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"{friends} friends share a dinner bill of {bill} rupees equally. How many rupees does each friend pay? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"{friends} मित्रांनी {bill} रुपयांचे जेवणाचे बिल समान वाटून घेतले. प्रत्येक मित्राला किती रुपये द्यावे लागतील? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"{friends} friends ne {bill} rupees cha dinner bill equally share kela. Pratyek friend kiti rupees pay karel? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 9: Tank Filling Time (10)
tank_cases = [(20, 300), (15, 225), (25, 500), (12, 180), (30, 450), (10, 240), (40, 600), (18, 270), (24, 360), (35, 700)]
for rate, cap in tank_cases:
    gt = str(cap // rate)
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"A pipe fills a water tank at {rate} liters per minute. How many minutes will it take to fill a {cap}-liter tank? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"एक पाईप दर मिनिटाला {rate} लिटर पाणी टाकीत भरतो. {cap} लिटरची टाकी भरण्यासाठी किती मिनिटे लागतील? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Ek pipe {rate} liters per minute ne water tank bharto. {cap}-liter chi tank bharayla kiti minutes lagtil? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1

# Type 10: Age Sum (10)
age_cases = [(14, 6), (12, 5), (18, 4), (20, 7), (15, 8), (10, 9), (22, 6), (16, 5), (11, 7), (25, 8)]
for age, diff in age_cases:
    gt = str(age + (age + diff))
    items.append({
        "id": f"reason_{idx:03d}", "category": "reasoning",
        "en": f"Rohan is {age} years old and his sister is {diff} years older than him. What is the sum of their ages? Solve briefly and end with: Answer: <number>",
        "mr_dev": f"रोहन {age} वर्षांचा आहे आणि त्याची बहीण त्याच्यापेक्षा {diff} वर्षांनी मोठी आहे. त्यांच्या वयाची बेरीज किती आहे? थोडक्यात सोडवा आणि शेवटी लिहा: Answer: <number>",
        "mr_mix": f"Rohan {age} years old ahe ani tyachi sister tyachyapeksha {diff} years mothi ahe. Tyanchya ages cha sum kiti ahe? Briefly solve kara ani end with: Answer: <number>",
        "ground_truth": gt
    })
    idx += 1


# ==========================================
# 2. FACTUAL QA (100 prompts)
# ==========================================
f_idx = 1

# 2A: World & Indian Capitals (30)
capitals = [
    ("Maharashtra", "महाराष्ट्राची", "Mumbai"), ("Japan", "जपानची", "Tokyo"),
    ("France", "फ्रान्सची", "Paris"), ("Germany", "जर्मनीची", "Berlin"),
    ("Italy", "इटलीची", "Rome"), ("Spain", "स्पेनची", "Madrid"),
    ("Russia", "रशियाची", "Moscow"), ("China", "चीनची", "Beijing"),
    ("South Korea", "दक्षिण कोरियाची", "Seoul"), ("Egypt", "इजिप्तची", "Cairo"),
    ("Australia", "ऑस्ट्रेलियाची", "Canberra"), ("Canada", "कॅनडाची", "Ottawa"),
    ("Brazil", "ब्राझीलची", "Brasilia"), ("United Kingdom", "युनायटेड किंगडमची", "London"),
    ("Thailand", "थायलंडची", "Bangkok"), ("Nepal", "नेपाळची", "Kathmandu"),
    ("Bangladesh", "बांगलादेशची", "Dhaka"), ("Karnataka", "कर्नाटकची", "Bengaluru"),
    ("Gujarat", "गुजरातची", "Gandhinagar"), ("Rajasthan", "राजस्थानची", "Jaipur"),
    ("Tamil Nadu", "तामिळनाडूची", "Chennai"), ("West Bengal", "पश्चिम बंगालची", "Kolkata"),
    ("Kerala", "केरळची", "Thiruvananthapuram"), ("Bihar", "बिहारची", "Patna"),
    ("Punjab", "पंजाबची", "Chandigarh"), ("Uttar Pradesh", "उत्तर प्रदेशची", "Lucknow"),
    ("Madhya Pradesh", "मध्य प्रदेशची", "Bhopal"), ("Goa", "गोव्याची", "Panaji"),
    ("Telangana", "तेलंगणाची", "Hyderabad"), ("Odisha", "ओडिशाची", "Bhubaneswar"),
]
for place_e, place_d, cap in capitals:
    items.append({
        "id": f"fact_{f_idx:03d}", "category": "factual",
        "en": f"What is the capital city of {place_e}? End with: Answer: <city>",
        "mr_dev": f"{place_d} राजधानी कोणते शहर आहे? शेवटी लिहा: Answer: <city>",
        "mr_mix": f"{place_e} chi capital city konti ahe? End with: Answer: <city>",
        "ground_truth": cap
    })
    f_idx += 1

# 2B: Chemical Symbols (20)
elements = [
    ("Gold", "सोन्याचे", "Au"), ("Silver", "चांदीचे", "Ag"), ("Iron", "लोखंडाचे", "Fe"),
    ("Sodium", "सोडियमचे", "Na"), ("Potassium", "पोटॅशियमचे", "K"), ("Oxygen", "ऑक्सिजनचे", "O"),
    ("Hydrogen", "हायड्रोजनचे", "H"), ("Carbon", "कार्बनचे", "C"), ("Nitrogen", "नायट्रोजनचे", "N"),
    ("Copper", "तांब्याचे", "Cu"), ("Mercury", "पाऱ्याचे", "Hg"), ("Lead", "शिशाचे", "Pb"),
    ("Calcium", "कॅल्शियमचे", "Ca"), ("Magnesium", "मॅग्नेशियमचे", "Mg"), ("Zinc", "जस्ताचे", "Zn"),
    ("Helium", "हेलियमचे", "He"), ("Chlorine", "क्लोरिनचे", "Cl"), ("Silicon", "सिलिकॉनचे", "Si"),
    ("Aluminum", "अ‍ॅल्युमिनियमचे", "Al"), ("Phosphorus", "फॉस्फरसचे", "P"),
]
for el_e, el_d, sym in elements:
    items.append({
        "id": f"fact_{f_idx:03d}", "category": "factual",
        "en": f"What is the chemical symbol for {el_e}? End with: Answer: <symbol>",
        "mr_dev": f"{el_d} रासायनिक चिन्ह काय आहे? शेवटी लिहा: Answer: <symbol>",
        "mr_mix": f"{el_e} cha chemical symbol kay ahe? End with: Answer: <symbol>",
        "ground_truth": sym
    })
    f_idx += 1

# 2C: General Science, Geography, History & India (50)
general_facts = [
    ("Which is the largest planet in our solar system?", "आपल्या सूर्यमालेतील सर्वात मोठा ग्रह कोणता आहे?", "Aplya solar system madhla saglyat motha planet konta ahe?", "Jupiter"),
    ("Which planet is known as the Red Planet?", "कोणत्या ग्रहाला लाल ग्रह म्हणून ओळखले जाते?", "Kontya planet la Red Planet mhanun olakhle jate?", "Mars"),
    ("Which planet is closest to the Sun?", "सूर्याच्या सर्वात जवळचा ग्रह कोणता आहे?", "Sun chya saglyat javalcha planet konta ahe?", "Mercury"),
    ("How many continents are there on Earth?", "पृथ्वीवर एकूण किती खंड आहेत?", "Earth var total kiti continents ahet?", "7"),
    ("What is the freezing point of water in degrees Celsius?", "पाण्याचा गोठणबिंदू किती अंश सेल्सिअस असतो?", "Water cha freezing point degrees Celsius madhe kiti asto?", "0"),
    ("What is the boiling point of water at sea level in degrees Celsius?", "समुद्रसपाटीवर पाण्याचा उत्कलनांक किती अंश सेल्सिअस असतो?", "Sea level var water cha boiling point degrees Celsius madhe kiti asto?", "100"),
    ("Which gas do plants primarily absorb for photosynthesis?", "प्रकाशसंश्लेषणासाठी वनस्पती प्रामुख्याने कोणता वायू शोषून घेतात?", "Photosynthesis sathi plants mainly konta gas absorb kartat?", "Carbon dioxide"),
    ("Which is the largest ocean on Earth?", "पृथ्वीवरील सर्वात मोठा महासागर कोणता आहे?", "Earth varil saglyat motha ocean konta ahe?", "Pacific"),
    ("In which Indian city is the Taj Mahal located?", "ताजमहाल भारतातील कोणत्या शहरात आहे?", "Taj Mahal India madhlya kontya city madhe located ahe?", "Agra"),
    ("Who wrote the Indian national anthem Jana Gana Mana?", "भारताचे राष्ट्रगीत 'जन गण मन' कोणी लिहिले?", "India cha national anthem Jana Gana Mana koni lihila?", "Rabindranath Tagore"),
    ("What is the largest mammal on Earth?", "पृथ्वीवरील सर्वात मोठा सस्तन प्राणी कोणता आहे?", "Earth varil saglyat motha mammal konta ahe?", "Blue whale"),
    ("What is the hardest natural substance on Earth?", "पृथ्वीवरील सर्वात कठीण नैसर्गिक पदार्थ कोणता आहे?", "Earth varil saglyat hard natural substance konta ahe?", "Diamond"),
    ("How many bones are in the adult human body?", "प्रौढ मानवी शरीरात एकूण किती हाडे असतात?", "Adult human body madhe total kiti bones astat?", "206"),
    ("Which organ pumps blood throughout the human body?", "मानवी शरीरात रक्त पंप करणारा अवयव कोणता आहे?", "Human body madhe blood pump karnara organ konta ahe?", "Heart"),
    ("Which is the longest river in India?", "भारतातील सर्वात लांब नदी कोणती आहे?", "India madhli saglyat lamb river konti ahe?", "Ganga"),
    ("What is the currency of Japan?", "जपानचे चलन काय आहे?", "Japan chi currency kay ahe?", "Yen"),
    ("What is the currency of the United Kingdom?", "युनायटेड किंगडमचे चलन काय आहे?", "United Kingdom chi currency kay ahe?", "Pound"),
    ("Who invented the telephone?", "टेलिफोनचा शोध कोणी लावला?", "Telephone cha shodh koni lavla?", "Alexander Graham Bell"),
    ("Who proposed the theory of relativity?", "सापेक्षतेचा सिद्धांत कोणी मांडला?", "Theory of relativity koni mandli?", "Albert Einstein"),
    ("Who discovered penicillin?", "पेनिसिलिनचा शोध कोणी लावला?", "Penicillin cha shodh koni lavla?", "Alexander Fleming"),
    ("Which is the smallest continent by land area?", "क्षेत्रफळानुसार सर्वात लहान खंड कोणता आहे?", "Land area nusar saglyat lahan continent konta ahe?", "Australia"),
    ("What is the highest mountain peak in the world?", "जगातील सर्वात उंच पर्वतशिखर कोणते आहे?", "World madhle saglyat unch mountain peak konte ahe?", "Mount Everest"),
    ("Which desert is the largest hot desert in the world?", "जगातील सर्वात मोठे उष्ण वाळवंट कोणते आहे?", "World madhle saglyat mothe hot desert konte ahe?", "Sahara"),
    ("What is the SI unit of electrical resistance?", "विद्युत रोधाचे SI एकक काय आहे?", "Electrical resistance cha SI unit kay ahe?", "Ohm"),
    ("What is the SI unit of force?", "बलाचे SI एकक काय आहे?", "Force cha SI unit kay ahe?", "Newton"),
    ("What is the SI unit of electric current?", "विद्युत प्रवाहाचे SI एकक काय आहे?", "Electric current cha SI unit kay ahe?", "Ampere"),
    ("Which vitamin is produced when human skin is exposed to sunlight?", "सूर्यप्रकाशामुळे मानवी त्वचेत कोणते जीवनसत्त्व तयार होते?", "Sunlight mule human skin madhe konta vitamin tayar hoto?", "Vitamin D"),
    ("Which planet has the most prominent ring system?", "कोणत्या ग्रहाभोवती सर्वात स्पष्ट कडी आहेत?", "Kontya planet bhovati saglyat prominent rings ahet?", "Saturn"),
    ("How many planets are in our solar system?", "आपल्या सूर्यमालेत एकूण किती ग्रह आहेत?", "Aplya solar system madhe total kiti planets ahet?", "8"),
    ("What is the main gas found in Earth's atmosphere?", "पृथ्वीच्या वातावरणात प्रामुख्याने कोणता वायू आढळतो?", "Earth chya atmosphere madhe mainly konta gas asto?", "Nitrogen"),
    ("Who was the first Prime Minister of India?", "भारताचे पहिले पंतप्रधान कोण होते?", "India che pahile Prime Minister kon hote?", "Jawaharlal Nehru"),
    ("In which year did India gain independence?", "भारताला कोणत्या वर्षी स्वातंत्र्य मिळाले?", "India la kontya year madhe independence milale?", "1947"),
    ("What is the national bird of India?", "भारताचा राष्ट्रीय पक्षी कोणता आहे?", "India cha national bird konta ahe?", "Peacock"),
    ("What is the national animal of India?", "भारताचा राष्ट्रीय प्राणी कोणता आहे?", "India cha national animal konta ahe?", "Tiger"),
    ("Which instrument is used to measure atmospheric pressure?", "वातावरणाचा दाब मोजण्यासाठी कोणते उपकरण वापरतात?", "Atmospheric pressure measure karayla konte instrument vapartat?", "Barometer"),
    ("Which instrument is used to measure temperature?", "तापमान मोजण्यासाठी कोणते उपकरण वापरतात?", "Temperature measure karayla konte instrument vapartat?", "Thermometer"),
    ("Which blood type is known as the universal donor?", "कोणता रक्तगट सार्वत्रिक दाता म्हणून ओळखला जातो?", "Konta blood group universal donor mhanun olakhla jato?", "O negative"),
    ("What is the powerhouse of the cell?", "पेशीचे ऊर्जाकेंद्र कोणाला म्हणतात?", "Cell che powerhouse konala mhantat?", "Mitochondria"),
    ("Who wrote the play Romeo and Juliet?", "'रोमियो अँड ज्युलिएट' हे नाटक कोणी लिहिले?", "Romeo and Juliet he play koni lihile?", "William Shakespeare"),
    ("Which metal is liquid at room temperature?", "कोणता धातू सामान्य तापमानाला द्रव अवस्थेत असतो?", "Konta metal room temperature la liquid asto?", "Mercury"),
    ("How many days are there in a leap year?", "लीप वर्षात एकूण किती दिवस असतात?", "Leap year madhe total kiti days astat?", "366"),
    ("How many degrees are in a right angle?", "काटकोनात किती अंश असतात?", "Right angle madhe kiti degrees astat?", "90"),
    ("What is the square root of 144?", "१४४ चे वर्गमूळ किती आहे?", "144 cha square root kiti ahe?", "12"),
    ("Which country is known as the Land of the Rising Sun?", "कोणत्या देशाला उगवत्या सूर्याचा देश म्हणतात?", "Kontya country la Land of the Rising Sun mhantat?", "Japan"),
    ("Which river flows through Egypt?", "इजिप्तमधून कोणती नदी वाहते?", "Egypt madhun konti river vahate?", "Nile"),
    ("What is the largest country in the world by land area?", "क्षेत्रफळानुसार जगातील सर्वात मोठा देश कोणता आहे?", "Land area nusar world madhla saglyat motha country konta ahe?", "Russia"),
    ("Which Indian city is known as the Pink City?", "भारतातील कोणत्या शहराला गुलाबी शहर म्हणतात?", "India madhlya kontya city la Pink City mhantat?", "Jaipur"),
    ("What is the national flower of India?", "भारताचे राष्ट्रीय फूल कोणते आहे?", "India cha national flower konta ahe?", "Lotus"),
    ("Which planet is closest in size to Earth?", "आकाराने पृथ्वीच्या सर्वात जवळचा ग्रह कोणता आहे?", "Size madhe Earth chya saglyat javalcha planet konta ahe?", "Venus"),
    ("What is the fastest land animal?", "जमिनीवरील सर्वात वेगवान प्राणी कोणता आहे?", "Saglyat fastest land animal konta ahe?", "Cheetah"),
]
for q_e, q_d, q_m, gt in general_facts:
    items.append({
        "id": f"fact_{f_idx:03d}", "category": "factual",
        "en": f"{q_e} End with: Answer: <value>",
        "mr_dev": f"{q_d} शेवटी लिहा: Answer: <value>",
        "mr_mix": f"{q_m} End with: Answer: <value>",
        "ground_truth": gt
    })
    f_idx += 1


# ==========================================
# 3. CLASSIFICATION (100 prompts: 34 Pos, 33 Neg, 33 Neu)
# ==========================================
class_data = [
    # Positive (34)
    ("The battery lasts two full days and the screen looks sharp.", "बॅटरी पूर्ण दोन दिवस टिकते आणि स्क्रीन छान दिसते.", "Battery full don divas tikte ani screen ekdam sharp disate.", "Positive"),
    ("Customer support resolved my refund issue within ten minutes.", "कस्टमर सपोर्टने माझा रिफंडचा प्रश्न दहा मिनिटांत सोडवला.", "Customer support ne majha refund issue daha minutes madhe solve kela.", "Positive"),
    ("This jacket is warm, lightweight, and fits perfectly.", "हे जॅकेट उबदार, हलके आहे आणि अगदी व्यवस्थित बसते.", "He jacket warm ahe, lightweight ahe, ani perfectly fit hote.", "Positive"),
    ("Great sound quality and comfortable ear cushions for long calls.", "उत्कृष्ट साउंड क्वालिटी आणि लांब कॉलसाठी आरामदायक इअर कुशन.", "Sound quality mast ahe ani long calls sathi ear cushions comfortable ahet.", "Positive"),
    ("The food was fresh, hot, and delivered ahead of time.", "जेवण ताजे, गरम होते आणि वेळेआधीच पोहोचले.", "Food fresh ani garam hota, ani time aadhi deliver jhala.", "Positive"),
    ("The teacher explained every concept clearly with simple examples.", "शिक्षकांनी प्रत्येक संकल्पना सोप्या उदाहरणांसह स्पष्ट समजावून सांगितली.", "Teacher ne pratyek concept simple examples sobat clearly explain kela.", "Positive"),
    ("Fast shipping and the packaging kept the glass completely safe.", "वेगवान डिलिव्हरी होती आणि पॅकेजिंगमुळे काच पूर्णपणे सुरक्षित राहिली.", "Shipping fast hota ani packaging mule glass ekdam safe rahila.", "Positive"),
    ("The hotel room was spotless and the staff was very polite.", "हॉटेलची खोली स्वच्छ होती आणि कर्मचारी खूप नम्र होते.", "Hotel room ekdam clean hota ani staff khup polite hota.", "Positive"),
    ("This laptop boots in five seconds and runs silently.", "हा लॅपटॉप पाच सेकंदात सुरू होतो आणि आवाज न करता चालतो.", "Ha laptop 5 seconds madhe boot hoto ani silent chalto.", "Positive"),
    ("Best coffee I have tasted in Pune this entire year.", "या संपूर्ण वर्षात पुण्यात मी प्यायलेली ही सर्वोत्तम कॉफी आहे.", "Ya purna varshat Pune madhe me pyayleli hi best coffee ahe.", "Positive"),
    ("The app interface is clean, fast, and very easy to navigate.", "अ‍ॅपचा इंटरफेस स्वच्छ, वेगवान आणि वापरण्यास खूप सोपा आहे.", "App cha interface clean, fast ani use karayla khup easy ahe.", "Positive"),
    ("The shoes are super comfortable even after walking ten kilometers.", "दहा किलोमीटर चालल्यानंतरही हे बूट खूप आरामदायक वाटतात.", "10 km chalun pan he shoes khup comfortable vattat.", "Positive"),
    ("Worth every rupee, the build quality feels solid and premium.", "प्रत्येक रुपया वसूल झाला, बांधणीची गुणवत्ता मजबूत आणि प्रीमियम वाटते.", "Pratyek rupee vasool jhala, build quality solid ani premium vatte.", "Positive"),
    ("The doctor listened patiently and answered all my questions.", "डॉक्टरांनी शांतपणे ऐकून घेतले आणि माझ्या सर्व प्रश्नांची उत्तरे दिली.", "Doctor ne patiently aikun ghetle ani majhya saglya questions che answers dile.", "Positive"),
    ("The train was spotless and arrived right on schedule.", "ट्रेन अगदी स्वच्छ होती आणि अगदी वेळेवर पोहोचली.", "Train ekdam clean hoti ani exact time var pohochli.", "Positive"),
    ("Amazing camera clarity even in low night lighting.", "रात्रीच्या कमी प्रकाशातही कॅमेऱ्याची स्पष्टता अप्रतिम आहे.", "Night chya low light madhe pan camera clarity amazing ahe.", "Positive"),
    ("The mechanic fixed the engine rattle in twenty minutes.", "मेकॅनिकने वीस मिनिटांत इंजिनचा आवाज दुरुस्त केला.", "Mechanic ne 20 minutes madhe engine cha awaj fix kela.", "Positive"),
    ("Very smooth checkout process with instant UPI confirmation.", "त्वरित UPI पुष्टीकरणासह चेकआउट प्रक्रिया खूप सुरळीत होती.", "Instant UPI confirmation sobat checkout process khup smooth hota.", "Positive"),
    ("The book kept me hooked from the very first chapter.", "पुस्तकाने मला पहिल्याच प्रकरणापासून खिळवून ठेवले.", "Book ne mala pahilya chapter pasun hooked thevla.", "Positive"),
    ("The AC cools the entire bedroom within five minutes.", "एसी पाच मिनिटांत संपूर्ण बेडरूम थंड करतो.", "AC 5 minutes madhe purna bedroom thanda karto.", "Positive"),
    ("Friendly baristas and plenty of power sockets for working.", "मैत्रीपूर्ण कर्मचारी आणि कामासाठी भरपूर पॉवर सॉकेट्स आहेत.", "Baristas friendly ahet ani kamasathi bharpur power sockets ahet.", "Positive"),
    ("The backpack has strong zippers and fits my laptop easily.", "बॅकपॅकच्या चेन मजबूत आहेत आणि माझा लॅपटॉप सहज बसतो.", "Backpack che zippers strong ahet ani majha laptop easily fit hoto.", "Positive"),
    ("Excellent value for money, I will definitely buy this again.", "पैशांचा उत्तम मोबदला मिळाला, मी हे नक्कीच पुन्हा खरेदी करेन.", "Value for money mast ahe, me he definitely parat buy karen.", "Positive"),
    ("The movie had brilliant acting and a gripping storyline.", "चित्रपटात उत्कृष्ट अभिनय आणि खिळवून ठेवणारी कथा होती.", "Movie madhe acting brilliant hoti ani story khup gripping hoti.", "Positive"),
    ("My internet speed doubled after switching to this fiber plan.", "हा फायबर प्लॅन घेतल्यानंतर माझा इंटरनेटचा वेग दुप्पट झाला.", "Ha fiber plan ghetlyavar majha internet speed double jhala.", "Positive"),
    ("The tailor stitched the kurta with great attention to detail.", "शिंप्याने कुर्ता खूप बारकाईने आणि छान शिवला आहे.", "Tailor ne kurta khup detail madhe ani chhan stitch kela ahe.", "Positive"),
    ("The museum exhibits were well organized and very informative.", "संग्रहालयातील प्रदर्शने नीटनेटकी आणि खूप माहितीपूर्ण होती.", "Museum exhibits well organized ani khup informative hote.", "Positive"),
    ("Love how quiet and energy efficient this ceiling fan is.", "हा सीलिंग फॅन किती शांत आणि वीज वाचवणारा आहे हे मला खूप आवडले.", "Ha ceiling fan kiti silent ani energy efficient ahe he mala khup avadla.", "Positive"),
    ("The biryani was aromatic and cooked to perfection.", "बिर्याणी सुगंधी होती आणि अगदी परिपूर्ण शिजवली होती.", "Biryani khup aromatic hoti ani perfectly cook keli hoti.", "Positive"),
    ("Quick replacement arrived the next morning without any hassle.", "कोणत्याही त्रासाशिवाय दुसऱ्या दिवशी सकाळी त्वरित बदली वस्तू आली.", "Kuthlyahi hassle shivay next morning replacement aala.", "Positive"),
    ("The keyboard feels tactile and makes typing effortless.", "कीबोर्ड टायपिंगसाठी खूप आरामदायक आणि अचूक वाटतो.", "Keyboard khup tactile vatto ani typing effortless hote.", "Positive"),
    ("The park is lush green and well maintained for morning joggers.", "सकाळी धावणाऱ्यांसाठी हे उद्यान हिरवेगार आणि नीटनेटके ठेवले आहे.", "Morning joggers sathi he park green ani well maintained ahe.", "Positive"),
    ("Great haircut, the stylist followed my instructions exactly.", "केस खूप छान कापले, स्टायलिस्टने माझ्या सूचनांचे तंतोतंत पालन केले.", "Haircut mast jhala, stylist ne majhya instructions exact follow kelya.", "Positive"),
    ("The power bank charges my phone three times on a single charge.", "पॉवर बँक एका चार्जमध्ये माझा फोन तीन वेळा चार्ज करते.", "Power bank eka charge madhe majha phone 3 times charge karte.", "Positive"),

    # Negative (33)
    ("The delivery was two days late and the box was damaged.", "डिलिव्हरी दोन दिवस उशिरा झाली आणि बॉक्स खराब झाला होता.", "Delivery don divas late jhali ani box damage hota.", "Negative"),
    ("The food arrived cold and the soup was way too salty.", "जेवण थंड आले आणि सूप खूपच खारट होते.", "Food thanda ala ani soup khupch kharat hota.", "Negative"),
    ("The app crashes every time I try to upload a photo.", "मी फोटो अपलोड करण्याचा प्रयत्न करतो तेव्हा प्रत्येक वेळी अ‍ॅप क्रॅश होते.", "Me photo upload karaycha try karto tevha pratyek veli app crash hote.", "Negative"),
    ("I waited forty minutes in line and the server was rude.", "मी रांगेत चाळीस मिनिटे थांबलो आणि सर्व्हर उद्धटपणे वागला.", "Me line madhe 40 minutes wait kela ani server khup rude hota.", "Negative"),
    ("The charger stopped working after just one week of use.", "फक्त एक आठवडा वापरल्यानंतर चार्जर बंद पडला.", "Fakt ek week use kelyavar charger band padla.", "Negative"),
    ("The hotel bathroom had a leaking tap and no hot water.", "हॉटेलच्या बाथरूममधील नळ गळत होता आणि गरम पाणी नव्हते.", "Hotel bathroom madhe tap leak hota ani hot water navhta.", "Negative"),
    ("Terrible audio quality, the microphone picks up constant static.", "ऑडिओ गुणवत्ता खूप खराब आहे, मायक्रोफोनमध्ये सतत आवाज येतो.", "Audio quality khup kharab ahe, mic madhe constant static yeto.", "Negative"),
    ("They sent the wrong size and refused to process an exchange.", "त्यांनी चुकीचा साईज पाठवला आणि बदलून देण्यास नकार दिला.", "Tyanni wrong size pathavla ani exchange karayla nakar dila.", "Negative"),
    ("The bus was overcrowded and the air conditioning did not work.", "बसमध्ये खूप गर्दी होती आणि एसी चालू नव्हता.", "Bus khup overcrowded hoti ani AC chalat navhta.", "Negative"),
    ("Overpriced meal with tiny portions and stale bread.", "खूप महागडे जेवण होते, प्रमाण कमी होते आणि भाकरी शिळी होती.", "Meal khup overpriced hota, portions lahan hote ani bread stale hota.", "Negative"),
    ("The Wi-Fi disconnects every ten minutes during video calls.", "व्हिडिओ कॉल दरम्यान दर दहा मिनिटांनी वाय-फाय खंडित होते.", "Video calls madhe dar 10 minutes la Wi-Fi disconnect hote.", "Negative"),
    ("The screen arrived with a dead pixel right in the center.", "स्क्रीनच्या अगदी मधोमध एक खराब पिक्सेल आलेला होता.", "Screen chya exact center madhe dead pixel aala hota.", "Negative"),
    ("Customer care kept me on hold for an hour and disconnected.", "कस्टमर केअरने मला तासभर होल्डवर ठेवले आणि कॉल कट केला.", "Customer care ne mala ek taas hold var thevla ani call cut kela.", "Negative"),
    ("The zipper broke on the very first day of college.", "कॉलेजच्या पहिल्याच दिवशी बॅगची चेन तुटली.", "College chya pahilya divshi bag chi zipper tutli.", "Negative"),
    ("The paint started peeling off the wall within two months.", "दोन महिन्यांतच भिंतीचा रंग निघू लागला.", "Don mahinyatach wall cha paint peel hovu lagla.", "Negative"),
    ("Completely useless manual with missing pages and blurry diagrams.", "पूर्णपणे निरुपयोगी पुस्तिका होती, पाने गायब होती आणि आकृत्या अस्पष्ट होत्या.", "Manual completely useless hota, pages missing hote ani diagrams blurry hote.", "Negative"),
    ("The laptop overheats badly even while browsing basic websites.", "साध्या वेबसाइट्स पाहतानाही लॅपटॉप खूप गरम होतो.", "Basic websites browse kartana pan laptop khup overheat hoto.", "Negative"),
    ("The flight was delayed by four hours with zero updates.", "कोणतीही माहिती न देता विमान चार तास उशिराने निघाले.", "Kuthlyahi update shivay flight 4 hours delay jhali.", "Negative"),
    ("The shoes gave me blisters within thirty minutes of walking.", "तीस मिनिटे चालल्यावरच या बुटांमुळे पायाला फोड आले.", "30 minutes chalunach ya shoes mule payala blisters aale.", "Negative"),
    ("The fabric shrank badly after a single gentle wash.", "फक्त एकदाच धुतल्यानंतर कापड खूप आकसले.", "Fakt ekda wash kelyavar fabric khup shrink jhala.", "Negative"),
    ("Worst customer experience, they charged my card twice.", "खूप वाईट अनुभव आला, त्यांनी माझ्या कार्डवरून दोनदा पैसे कापले.", "Worst experience hota, tyanni majhya card varun donda charge kela.", "Negative"),
    ("The movie was painfully slow and the ending made no sense.", "चित्रपट खूप संथ होता आणि शेवटाला काहीच अर्थ नव्हता.", "Movie khup slow hoti ani ending la kahich sense navhta.", "Negative"),
    ("The mouse scroll wheel stopped responding after ten days.", "दहा दिवसांनंतर माऊसचे स्क्रोल व्हील काम करणे बंद झाले.", "10 days nantar mouse cha scroll wheel respond karna band jhala.", "Negative"),
    ("The room smelled of smoke even though I booked non-smoking.", "मी नॉन-स्मोकिंग रूम बुक केली असूनही खोलीत धुराचा वास येत होता.", "Non-smoking book karun pan room madhe smoke cha smell yet hota.", "Negative"),
    ("The battery drains from 100% to 20% in just two hours.", "बॅटरी फक्त दोन तासांत १००% वरून २०% वर येते.", "Battery fakt 2 hours madhe 100% varun 20% var yete.", "Negative"),
    ("The coffee tasted burnt and was barely lukewarm.", "कॉफीला जळकट चव होती आणि ती जेमतेम कोमट होती.", "Coffee burnt taste karat hoti ani barely lukewarm hoti.", "Negative"),
    ("The delivery driver left the package in the rain without calling.", "डिलिव्हरी ड्रायव्हरने कॉल न करता पार्सल पावसात सोडून दिले.", "Delivery driver ne call na karta package pausat thevun dila.", "Negative"),
    ("Too many intrusive ads make this free app unusable.", "खूप जास्त जाहिरातींमुळे हे मोफत अ‍ॅप वापरण्यायोग्य राहिले नाही.", "Khup jast ads mule he free app unusable jhala ahe.", "Negative"),
    ("The chair wobbles dangerously because the legs are uneven.", "पाय असमान असल्यामुळे खुर्ची धोकादायकपणे हलते.", "Legs uneven aslyamule chair dangerously wobble hote.", "Negative"),
    ("The headphones hurt my ears after just fifteen minutes.", "फक्त पंधरा मिनिटांनंतर हेडफोन्समुळे माझे कान दुखू लागतात.", "Fakt 15 minutes nantar headphones mule majhe ears dukhtat.", "Negative"),
    ("The website froze during payment and deducted my balance.", "पेमेंट दरम्यान वेबसाइट अडकली आणि माझे पैसे कट झाले.", "Payment chya veli website freeze jhali ani balance deduct jhala.", "Negative"),
    ("Poorly stitched seams that started tearing immediately.", "शिवण खूप कमकुवत होती जी लगेच उसवू लागली.", "Stitching khup poor hoti ji lagech tear hovu lagli.", "Negative"),
    ("The fan makes a loud clicking noise all night long.", "पंखा रात्रभर मोठा खटखट आवाज करतो.", "Fan ratrabhar loud clicking noise karto.", "Negative"),

    # Neutral (33)
    ("The train departed from Platform 3 at 8:00 AM.", "ट्रेन सकाळी ८:०० वाजता प्लॅटफॉर्म ३ वरून सुटली.", "Train sakali 8:00 AM la Platform 3 varun sutli.", "Neutral"),
    ("The store opens at 10 AM and closes at 9 PM.", "दुकान सकाळी १० वाजता उघडते आणि रात्री ९ वाजता बंद होते.", "Store sakali 10 AM la open hote ani ratri 9 PM la close hote.", "Neutral"),
    ("The package weighs 1.5 kilograms and ships from Mumbai.", "पार्सलचे वजन १.५ किलोग्रॅम आहे आणि ते मुंबईतून पाठवले जाते.", "Package cha weight 1.5 kg ahe ani te Mumbai madhun ship hote.", "Neutral"),
    ("The meeting is scheduled for Thursday at 3:30 PM.", "बैठक गुरुवारी दुपारी ३:३० वाजता नियोजित आहे.", "Meeting Thursday la 3:30 PM la scheduled ahe.", "Neutral"),
    ("The laptop comes with 16 GB of RAM and a 512 GB SSD.", "लॅपटॉपमध्ये १६ जीबी रॅम आणि ५१२ जीबी एसएसडी आहे.", "Laptop madhe 16 GB RAM ani 512 GB SSD yeto.", "Neutral"),
    ("The library is located on the second floor of the main building.", "ग्रंथालय मुख्य इमारतीच्या दुसऱ्या मजल्यावर आहे.", "Library main building chya second floor var located ahe.", "Neutral"),
    ("The exam consists of fifty multiple choice questions.", "परीक्षेत पन्नास बहुपर्यायी प्रश्न आहेत.", "Exam madhe 50 multiple choice questions ahet.", "Neutral"),
    ("The bus stops at Kolhapur, Karad, and Satara on the way.", "बस वाटेत कोल्हापूर, कराड आणि सातारा येथे थांबते.", "Bus watet Kolhapur, Karad ani Satara la stop hote.", "Neutral"),
    ("The water bottle has a capacity of one liter.", "पाण्याच्या बाटलीची क्षमता एक लिटर आहे.", "Water bottle chi capacity one liter ahe.", "Neutral"),
    ("The bank remains closed on the second and fourth Saturday.", "बँक दुसऱ्या आणि चौथ्या शनिवारी बंद असते.", "Bank second ani fourth Saturday la close aste.", "Neutral"),
    ("The invoice was generated on March 12 and sent by email.", "बिल १२ मार्च रोजी तयार करून ईमेलद्वारे पाठवले गेले.", "Invoice March 12 la generate jhala ani email ne pathavla.", "Neutral"),
    ("The phone is available in black, blue, and silver colors.", "हा फोन काळ्या, निळ्या आणि चंदेरी रंगांमध्ये उपलब्ध आहे.", "Ha phone black, blue ani silver colors madhe available ahe.", "Neutral"),
    ("The bridge spans 400 meters across the river.", "हा पूल नदीवर ४०० मीटर लांब पसरलेला आहे.", "Ha bridge river var 400 meters span karto.", "Neutral"),
    ("The seminar will cover cloud computing and data security.", "सेमिनारमध्ये क्लाउड कॉम्प्युटिंग आणि डेटा सुरक्षेवर चर्चा होईल.", "Seminar madhe cloud computing ani data security cover honar ahe.", "Neutral"),
    ("The ticket counter is next to the main entrance gate.", "तिकीट खिडकी मुख्य प्रवेशद्वाराच्या शेजारी आहे.", "Ticket counter main entrance gate chya shejari ahe.", "Neutral"),
    ("The update file size is approximately 450 megabytes.", "अपडेट फाइलचा आकार सुमारे ४५० मेगाबाईट्स आहे.", "Update file chi size approximately 450 MB ahe.", "Neutral"),
    ("The recipe requires two cups of flour and one cup of milk.", "या कृतीसाठी दोन कप पीठ आणि एक कप दूध लागते.", "Ya recipe sathi don cup flour ani ek cup milk lagte.", "Neutral"),
    ("The flight duration from Pune to Delhi is two hours.", "पुण्याहून दिल्लीला जाण्यासाठी विमानाला दोन तास लागतात.", "Pune to Delhi flight duration don taas ahe.", "Neutral"),
    ("The office uses Linux servers for hosting internal tools.", "कार्यालय अंतर्गत साधने होस्ट करण्यासाठी लिनक्स सर्व्हर वापरते.", "Office internal tools host karayla Linux servers use karte.", "Neutral"),
    ("The warranty covers hardware defects for twelve months.", "वॉरंटी बारा महिन्यांसाठी हार्डवेअर दोष कव्हर करते.", "Warranty 12 months sathi hardware defects cover karte.", "Neutral"),
    ("The auditorium has a seating capacity of 300 people.", "सभागृहात ३०० लोकांची बसण्याची क्षमता आहे.", "Auditorium chi seating capacity 300 people ahe.", "Neutral"),
    ("The parcel was scanned at the Pune sorting hub at midnight.", "मध्यरात्री पुण्याच्या सॉर्टिंग हबवर पार्सल स्कॅन केले गेले.", "Parcel midnight la Pune sorting hub var scan jhala.", "Neutral"),
    ("The jacket is made of 80% cotton and 20% polyester.", "हे जॅकेट ८०% कापूस आणि २०% पॉलिस्टरपासून बनवले आहे.", "He jacket 80% cotton ani 20% polyester pasun banavle ahe.", "Neutral"),
    ("The train has twelve sleeper coaches and four AC coaches.", "ट्रेनला बारा स्लीपर डबे आणि चार एसी डबे आहेत.", "Train la 12 sleeper coaches ani 4 AC coaches ahet.", "Neutral"),
    ("The registration deadline is Friday at 5:00 PM.", "नोंदणीची अंतिम मुदत शुक्रवारी संध्याकाळी ५:०० वाजेपर्यंत आहे.", "Registration chi deadline Friday la 5:00 PM ahe.", "Neutral"),
    ("The cable length is two meters with USB-C connectors.", "केबलची लांबी दोन मीटर असून तिला USB-C कनेक्टर आहेत.", "Cable chi length 2 meters ahe ani USB-C connectors ahet.", "Neutral"),
    ("The weather forecast predicts 28 degrees Celsius tomorrow.", "हवामान अंदाजानुसार उद्या २८ अंश सेल्सिअस तापमान असेल.", "Weather forecast nusar udya 28 degrees Celsius asel.", "Neutral"),
    ("The document has fourteen pages and three appendices.", "दस्तऐवजात चौदा पाने आणि तीन परिशिष्टे आहेत.", "Document madhe 14 pages ani 3 appendices ahet.", "Neutral"),
    ("The parking lot accepts both cash and digital payments.", "पार्किंगमध्ये रोख आणि डिजिटल दोन्ही पेमेंट स्वीकारले जातात.", "Parking lot madhe cash ani digital payments donhi accept kartat.", "Neutral"),
    ("The course runs for six weeks starting in January.", "हा अभ्यासक्रम जानेवारीपासून सहा आठवडे चालतो.", "Ha course January madhe start hoto ani 6 weeks chalto.", "Neutral"),
    ("The printer supports A4 and legal paper sizes.", "प्रिंटर A4 आणि लीगल पेपर साईजला सपोर्ट करतो.", "Printer A4 ani legal paper sizes support karto.", "Neutral"),
    ("The museum is open to visitors from Tuesday to Sunday.", "संग्रहालय मंगळवार ते रविवार पर्यटकांसाठी खुले असते.", "Museum Tuesday te Sunday visitors sathi open aste.", "Neutral"),
    ("The battery voltage is rated at 3.7 volts.", "बॅटरीचा व्होल्टेज ३.७ व्होल्ट आहे.", "Battery cha voltage 3.7 volts rated ahe.", "Neutral"),
]

for c_idx, (s_e, s_d, s_m, label) in enumerate(class_data, start=1):
    items.append({
        "id": f"class_{c_idx:03d}", "category": "classification",
        "en": f"Classify the sentiment as Positive, Negative, or Neutral: '{s_e}' End with: Answer: <label>",
        "mr_dev": f"भाव Positive, Negative किंवा Neutral म्हणून वर्गीकृत करा: '{s_d}' शेवटी लिहा: Answer: <label>",
        "mr_mix": f"Sentiment Positive, Negative, or Neutral madhe classify kara: '{s_m}' End with: Answer: <label>",
        "ground_truth": label
    })

assert len(items) == 300, f"Expected 300 items, got {len(items)}"

out_path = "data/benchmark.jsonl"
with open(out_path, "w", encoding="utf-8") as f:
    for item in items:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"Successfully generated {len(items)} parallel prompts ({len(items)*3} total evaluations) -> {out_path}")

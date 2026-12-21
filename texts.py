"""
texts.py - every word on the screen, in 3 languages: (English, Hinglish, Hindi).
To change any sentence, change it here. Nothing else needs to change.
"""

APP_NAME = "Claimwise"              # <- change the name here, in one place
CONTACT_WHATSAPP = ""               # <- your WhatsApp number with country code, digits only, e.g. "919876543210"

LANGS = {"English": "en", "Hinglish": "hg", "हिंदी": "hi"}
_IDX = {"en": 0, "hg": 1, "hi": 2}

T = {
    # ---------- top bar / footer ----------
    "tagline": ("Get back the money brands owe you",
                "Brands ke paas phansa paisa wapas laao",
                "कंपनियों के पास फंसा पैसा वापस पाइए"),
    "nav_home": ("Home", "Home", "होम"),
    "footer": ("Your files are read only to make your report. They are never saved.",
               "Aapki files sirf report banane ke liye padhi jaati hain. Kabhi save nahi hoti.",
               "आपकी फ़ाइलें सिर्फ़ रिपोर्ट बनाने के लिए पढ़ी जाती हैं। कभी सेव नहीं होतीं।"),

    # ---------- home ----------
    "badge": ("For FMCG distributors & super stockists",
              "FMCG distributors aur super stockists ke liye",
              "FMCG डिस्ट्रीब्यूटर और सुपर स्टॉकिस्ट के लिए"),
    "hero_1": ("Find every rupee", "Har company ke paas", "हर कंपनी के पास"),
    "hero_2": ("stuck with your brands", "phansa ek-ek rupaya dhoondho", "फंसा एक-एक रुपया खोजिए"),
    "hero_sub": ("Upload your Tally or Excel files. In 2 minutes, see which brand owes you how much, "
                 "and exactly what to do first.",
                 "Apni Tally ya Excel file daalo. 2 minute mein dekho kaunsi company ka kitna paisa baaki hai, "
                 "aur sabse pehle kya karna hai.",
                 "अपनी Tally या Excel फ़ाइल डालिए। 2 मिनट में देखिए किस कंपनी पर आपका कितना पैसा बाकी है, "
                 "और सबसे पहले क्या करना है।"),
    "cta_try": ("Check my files free  →", "Free mein check karo  →", "मुफ़्त में जांचें  →"),
    "cta_demo": ("See a demo", "Demo dekho", "डेमो देखें"),
    "trust_1": ("100% free check", "Bilkul free", "बिल्कुल मुफ़्त"),
    "trust_2": ("Files never saved", "Files save nahi hoti", "फ़ाइलें सेव नहीं होतीं"),
    "trust_3": ("Tally · Excel · CSV", "Tally · Excel · CSV", "Tally · Excel · CSV"),
    "mock_title": ("Money stuck with brands", "Brands ke paas phansa paisa", "कंपनियों के पास फंसा पैसा"),
    "mock_l1": ("Claims not paid", "Claim nahi mila", "क्लेम नहीं मिला"),
    "mock_l2": ("Paid less", "Kam paisa aaya", "कम पैसा आया"),
    "mock_l3": ("Stock not selling", "Maal nahi bika", "माल नहीं बिका"),

    "how_kicker": ("How it works", "Kaise kaam karta hai", "यह कैसे काम करता है"),
    "how_title": ("Three steps. No training needed.", "Teen step. Kuch seekhna nahi.",
                  "तीन कदम। कुछ सीखना नहीं।"),
    "how_1t": ("Add your files", "Files daalo", "फ़ाइलें डालिए"),
    "how_1d": ("Claims, credit notes, stock. One file or many, straight from Tally or Excel.",
               "Claims, credit notes, stock. Ek file ho ya bahut saari, seedha Tally ya Excel se.",
               "क्लेम, क्रेडिट नोट, स्टॉक। एक फ़ाइल हो या कई, सीधे Tally या Excel से।"),
    "how_2t": ("We check every column", "Hum har column check karte hain", "हम हर कॉलम जांचते हैं"),
    "how_2d": ("Messy names, mixed dates, ₹ signs, brand spelled 3 ways. We clean it all.",
               "Ulte-seedhe naam, alag dates, ₹ ke sign, ek brand 3 tarah likha. Sab saaf kar dete hain.",
               "उल्टे-सीधे नाम, अलग तारीखें, ₹ के निशान, एक ब्रांड 3 तरह लिखा। हम सब साफ़ कर देते हैं।"),
    "how_3t": ("See your money", "Apna paisa dekho", "अपना पैसा देखिए"),
    "how_3d": ("One short page: how much is stuck, with whom, and who to call first.",
               "Ek chhota page: kitna phansa hai, kiske paas, aur pehle kisko call karna hai.",
               "एक छोटा पेज: कितना फंसा है, किसके पास, और पहले किसे फ़ोन करना है।"),

    "find_kicker": ("What we find", "Hum kya dhoondhte hain", "हम क्या खोजते हैं"),
    "find_title": ("The money that quietly disappears", "Woh paisa jo chupchaap gayab ho jaata hai",
                   "वह पैसा जो चुपचाप गायब हो जाता है"),
    "find_1t": ("Claims never paid", "Claim jo kabhi nahi mile", "क्लेम जो कभी नहीं मिले"),
    "find_1d": ("Scheme, damage and expiry claims you raised, still waiting for a credit note.",
                "Scheme, damage, expiry ke claim jo aapne bheje, credit note ab tak nahi aaya.",
                "स्कीम, डैमेज, एक्सपायरी के क्लेम जो आपने भेजे, क्रेडिट नोट अब तक नहीं आया।"),
    "find_2t": ("Paid less than claimed", "Claim se kam paisa", "क्लेम से कम पैसा"),
    "find_2d": ("The brand paid, but cut a part quietly. Most people never notice.",
                "Company ne paisa diya, par chupchaap kaat liya. Zyada log dhyaan hi nahi dete.",
                "कंपनी ने पैसा दिया, पर चुपचाप काट लिया। ज़्यादातर लोग ध्यान ही नहीं देते।"),
    "find_3t": ("Stock not selling", "Maal jo bik nahi raha", "माल जो बिक नहीं रहा"),
    "find_3d": ("Cases lying in the godown with your money blocked inside them.",
                "Godown mein pade cases, jinme aapka paisa band hai.",
                "गोदाम में पड़े केस, जिनमें आपका पैसा बंद है।"),
    "find_4t": ("Claims going too old", "Purane hote claims", "पुराने होते क्लेम"),
    "find_4d": ("Claims older than 90 days, which brands often reject.",
                "90 din se purane claims, jo companies aksar reject kar deti hain.",
                "90 दिन से पुराने क्लेम, जिन्हें कंपनियां अक्सर रिजेक्ट कर देती हैं।"),
    "band_title": ("Your money is waiting. Check it in 2 minutes.",
                   "Aapka paisa intezaar kar raha hai. 2 minute mein check karo.",
                   "आपका पैसा इंतज़ार कर रहा है। 2 मिनट में जांचिए।"),

    # ---------- upload ----------
    "step": ("Step {n} of 3", "Step {n} / 3", "चरण {n} / 3"),
    "up_title": ("Add your files", "Apni files daalo", "अपनी फ़ाइलें डालिए"),
    "up_sub": ("Put all your files in the box below. If everything is in one file, just add that one file.",
               "Saari files neeche box mein daal do. Sab ek hi file mein hai? Toh bas wahi ek file daal do.",
               "सारी फ़ाइलें नीचे बॉक्स में डालिए। सब एक ही फ़ाइल में है? तो बस वही एक फ़ाइल डालिए।"),
    "drop_title": ("Drop your Excel or CSV files here", "Excel ya CSV files yahan daalo",
                   "Excel या CSV फ़ाइलें यहां डालिए"),
    "drop_sub": ("or click to choose · many files or many sheets are fine",
                 "ya click karke chuno · kai files ya kai sheets, sab chalega",
                 "या क्लिक करके चुनिए · कई फ़ाइलें या कई शीट, सब चलेगा"),
    "what_title": ("What to add", "Kya daalna hai", "क्या डालना है"),
    "what_1": ("Claims list", "Claims ki list", "क्लेम की लिस्ट"),
    "what_1d": ("Brand, amount, date. Claim number if you have it.",
                "Company, amount, date. Claim number ho toh achha.",
                "कंपनी, राशि, तारीख। क्लेम नंबर हो तो अच्छा।"),
    "what_2": ("Money received", "Mila hua paisa", "मिला हुआ पैसा"),
    "what_2d": ("Credit notes or payments from brands.", "Companies ke credit notes ya payments.",
                "कंपनियों के क्रेडिट नोट या पेमेंट।"),
    "what_3": ("Stock report", "Stock report", "स्टॉक रिपोर्ट"),
    "what_3d": ("Bought, sold or closing stock with rate.", "Kharida, becha ya closing stock, rate ke saath.",
                "खरीदा, बेचा या क्लोज़िंग स्टॉक, रेट के साथ।"),
    "must": ("Needed", "Zaroori", "ज़रूरी"),
    "optional": ("Optional", "Ho toh achha", "हो तो अच्छा"),
    "ready": ("{n} file(s) ready", "{n} file ready", "{n} फ़ाइल तैयार"),
    "btn_check": ("Check my files  →", "Files check karo  →", "फ़ाइलें जांचें  →"),
    "btn_sample": ("No file handy? Use our sample", "File nahi hai? Sample se dekho", "फ़ाइल नहीं है? सैंपल से देखिए"),
    "btn_clear": ("Remove all", "Sab hatao", "सब हटाइए"),
    "back": ("←  Back", "←  Wapas", "←  वापस"),
    "no_files": ("Add at least one file to continue.", "Aage badhne ke liye kam se kam ek file daalo.",
                 "आगे बढ़ने के लिए कम से कम एक फ़ाइल डालिए।"),

    # ---------- checking ----------
    "ck_1": ("Opening your files…", "Files khol rahe hain…", "फ़ाइलें खोल रहे हैं…"),
    "ck_2": ("Reading every sheet…", "Har sheet padh rahe hain…", "हर शीट पढ़ रहे हैं…"),
    "ck_3": ("Checking every column…", "Har column check kar rahe hain…", "हर कॉलम जांच रहे हैं…"),
    "ck_4": ("Cleaning amounts, dates and brand names…", "Amount, date aur brand naam saaf kar rahe hain…",
             "राशि, तारीख और ब्रांड नाम साफ़ कर रहे हैं…"),
    "ck_title": ("We checked your files", "Humne aapki files check kar li", "हमने आपकी फ़ाइलें जांच लीं"),
    "ck_sub_ok": ("Everything looks right. Have a quick look, then see your report.",
                  "Sab sahi lag raha hai. Ek baar dekh lo, phir report dekho.",
                  "सब सही लग रहा है। एक बार देख लीजिए, फिर रिपोर्ट देखिए।"),
    "ck_sub_fix": ("A few things need your help. Fix the red ones below.",
                   "Kuch cheezon mein aapki madad chahiye. Neeche laal wale theek karo.",
                   "कुछ चीज़ों में आपकी मदद चाहिए। नीचे लाल वाले ठीक कीजिए।"),
    "k_claims": ("Claims list", "Claims ki list", "क्लेम की लिस्ट"),
    "k_payments": ("Money received", "Mila hua paisa", "मिला हुआ पैसा"),
    "k_stock": ("Stock report", "Stock report", "स्टॉक रिपोर्ट"),
    "k_ignore": ("Not needed", "Zaroorat nahi", "ज़रूरत नहीं"),
    "checked": ("{n} rows checked and cleaned", "{n} rows check aur saaf ho gayi", "{n} पंक्तियां जांची और साफ़ की गईं"),
    "dupes": ("{n} claims were in two files, counted once", "{n} claims do files mein the, ek baar gine",
              "{n} क्लेम दो फ़ाइलों में थे, एक बार गिने"),
    "ignored_hint": ("We'll skip this sheet. If it has claims, payments or stock, choose it on the right.",
                     "Yeh sheet chhod denge. Agar ismein claims, payment ya stock hai, toh right side se chuno.",
                     "यह शीट छोड़ देंगे। अगर इसमें क्लेम, पेमेंट या स्टॉक है, तो दाईं ओर से चुनिए।"),
    "rows": ("{n} rows", "{n} rows", "{n} पंक्तियां"),
    "sheet_is": ("This sheet is", "Yeh sheet hai", "यह शीट है"),
    "fix_cols": ("Check / change columns", "Columns dekho / badlo", "कॉलम देखें / बदलें"),
    "not_in_file": ("— not in file —", "— file mein nahi —", "— फ़ाइल में नहीं —"),
    "missing": ("Couldn't find: {x}", "Nahi mila: {x}", "नहीं मिला: {x}"),
    "unreadable": ("Couldn't open this file", "Yeh file khul nahi payi", "यह फ़ाइल खुल नहीं पाई"),
    "skipped_rows": ("{s} empty or total rows skipped", "{s} khaali ya total rows chhod di",
                     "{s} खाली या टोटल पंक्तियां छोड़ दीं"),
    "merged": ("Same brand written differently, joined: {x}", "Ek hi brand alag tarah likha tha, jod diya: {x}",
               "एक ही ब्रांड अलग तरह लिखा था, जोड़ दिया: {x}"),
    "need_main": ("We need at least a claims list or a stock report. Tell us which sheet has it.",
                  "Kam se kam claims list ya stock report chahiye. Batao kaunsi sheet mein hai.",
                  "कम से कम क्लेम लिस्ट या स्टॉक रिपोर्ट चाहिए। बताइए कौन सी शीट में है।"),
    "btn_result": ("Show my money report  →", "Meri report dikhao  →", "मेरी रिपोर्ट दिखाइए  →"),
    "preview": ("First rows of this sheet", "Is sheet ki pehli lines", "इस शीट की पहली पंक्तियां"),

    # column names shown to the user
    "f_claim_id": ("Claim number", "Claim number", "क्लेम नंबर"),
    "f_brand": ("Brand / company", "Brand / company", "ब्रांड / कंपनी"),
    "f_claim_type": ("Claim type", "Claim type", "क्लेम का प्रकार"),
    "f_amount_claimed": ("Claim amount", "Claim amount", "क्लेम राशि"),
    "f_date_raised": ("Claim date", "Claim date", "क्लेम की तारीख"),
    "f_amount_paid": ("Amount received", "Mila hua amount", "मिली राशि"),
    "f_date_paid": ("Date received", "Paisa milne ki date", "पैसा मिलने की तारीख"),
    "f_sku": ("Item", "Item", "आइटम"),
    "f_cost_per_case": ("Rate", "Rate", "रेट"),
    "f_cases_bought": ("Bought (qty)", "Kharida (qty)", "खरीदा (मात्रा)"),
    "f_cases_sold": ("Sold (qty)", "Becha (qty)", "बेचा (मात्रा)"),
    "f_unsold_value": ("Stock value", "Stock value", "स्टॉक मूल्य"),
    "f_closing_qty": ("Closing stock (qty)", "Closing stock (qty)", "क्लोज़िंग स्टॉक (मात्रा)"),

    # ---------- result ----------
    "r_kicker": ("Your money report", "Aapki money report", "आपकी मनी रिपोर्ट"),
    "r_head": ("{x} of your money is stuck", "Aapka {x} phansa hua hai", "आपका {x} फंसा हुआ है"),
    "r_sub": ("with {b} brands. Here's how to get it back.",
              "{b} companies ke paas. Neeche dekho kaise wapas laana hai.",
              "{b} कंपनियों के पास। नीचे देखिए कैसे वापस लाना है।"),
    "tile_pending": ("Claims not paid", "Claim nahi mila", "क्लेम नहीं मिला"),
    "tile_short": ("Paid less than claimed", "Claim se kam mila", "क्लेम से कम मिला"),
    "tile_unsold": ("Stock not selling", "Maal nahi bik raha", "माल नहीं बिक रहा"),
    "n_claims": ("{n} claims", "{n} claims", "{n} क्लेम"),
    "n_cases": ("{n} cases in godown", "Godown mein {n} cases", "गोदाम में {n} केस"),
    "no_data": ("No file added", "File nahi daali", "फ़ाइल नहीं डाली"),
    "old_warn": ("{x} is older than 90 days. Brands often reject claims this old. Act this week.",
                 "{x} 90 din se purana hai. Itne purane claim companies aksar reject kar deti hain. Isi hafte kuch karo.",
                 "{x} 90 दिन से पुराना है। इतने पुराने क्लेम कंपनियां अक्सर रिजेक्ट कर देती हैं। इसी हफ़्ते कुछ कीजिए।"),
    "act_title": ("Do these first", "Sabse pehle yeh karo", "सबसे पहले यह कीजिए"),
    "act_sub": ("Biggest money first. One tap sends a ready reminder.",
                "Sabse bada paisa pehle. Ek tap mein reminder chala jaayega.",
                "सबसे बड़ा पैसा पहले। एक टैप में रिमाइंडर चला जाएगा।"),
    "act_claims": ("{n} claims pending · oldest {d} days", "{n} claims baaki · sabse purana {d} din",
                   "{n} क्लेम बाकी · सबसे पुराना {d} दिन"),
    "act_claims_do": ("Call the brand's sales officer and ask for credit notes.",
                      "Company ke sales officer ko call karo aur credit note maango.",
                      "कंपनी के सेल्स ऑफ़िसर को फ़ोन कीजिए और क्रेडिट नोट मांगिए।"),
    "act_stock": ("{n} cases not selling", "{n} cases bik nahi rahe", "{n} केस बिक नहीं रहे"),
    "act_stock_do": ("Ask the brand to take it back or give a scheme to clear it.",
                     "Company se maal wapas lene ya scheme dene ko bolo.",
                     "कंपनी से माल वापस लेने या स्कीम देने को कहिए।"),
    "btn_wa": ("Send reminder on WhatsApp", "WhatsApp pe reminder bhejo", "WhatsApp पर रिमाइंडर भेजें"),
    "card_title": ("Brand report card", "Company report card", "कंपनी रिपोर्ट कार्ड"),
    "card_sub": ("Who pays on time, and who doesn't", "Kaun time pe deta hai, kaun nahi",
                 "कौन समय पर देता है, कौन नहीं"),
    "light_red": ("Bad", "Kharab", "खराब"),
    "light_yellow": ("Slow", "Dheema", "धीमा"),
    "light_green": ("Good", "Achha", "अच्छा"),
    "why_days": ("pays in {d} days", "{d} din mein deta hai", "{d} दिन में देता है"),
    "why_nopay": ("hasn't paid any claim yet", "abhi tak ek bhi claim nahi diya", "अभी तक एक भी क्लेम नहीं दिया"),
    "why_short": ("cut money in {k} of {n} payments", "{n} mein se {k} baar paisa kaata", "{n} में से {k} बार पैसा काटा"),
    "why_sold": ("only {p}% stock sold", "sirf {p}% maal bika", "सिर्फ़ {p}% माल बिका"),
    "more_brands": ("+ {n} more brands in the Excel file", "+ {n} aur companies Excel file mein",
                    "+ {n} और कंपनियां Excel फ़ाइल में"),
    "dl": ("Download full follow-up list (Excel)", "Poori follow-up list download karo (Excel)",
           "पूरी फ़ॉलो-अप लिस्ट डाउनलोड करें (Excel)"),
    "cta_title": ("Want this money back without the chasing?", "Bina peeche pade yeh paisa wapas chahiye?",
                  "बिना पीछे पड़े यह पैसा वापस चाहिए?"),
    "cta_sub": ("We prepare your claim files and follow up with brands for you. "
                "You pay only a small share of what comes back.",
                "Hum aapki claim files banayenge aur companies se follow-up karenge. "
                "Aap sirf wapas aaye paise ka chhota hissa dete ho.",
                "हम आपकी क्लेम फ़ाइलें बनाएंगे और कंपनियों से फ़ॉलो-अप करेंगे। "
                "आप सिर्फ़ वापस आए पैसे का छोटा हिस्सा देते हैं।"),
    "cta_btn": ("Talk to us on WhatsApp", "WhatsApp pe baat karo", "WhatsApp पर बात करें"),
    "again": ("Check other files", "Doosri files check karo", "दूसरी फ़ाइलें जांचें"),
    "how_note_by_claim_id": ("Payments matched by claim number.", "Payment claim number se milaye.",
                             "पेमेंट क्लेम नंबर से मिलाए।"),
    "how_note_register": ("Payments read from your claims register.", "Payment aapke register se padhe.",
                          "पेमेंट आपके रजिस्टर से पढ़े।"),
    "how_note_by_brand_oldest_first": ("No claim numbers on payments, so we matched by brand, oldest claim first.",
                                       "Payment pe claim number nahi tha, toh brand se milaya, purana claim pehle.",
                                       "पेमेंट पर क्लेम नंबर नहीं था, तो ब्रांड से मिलाया, पुराना क्लेम पहले।"),
    "how_note_mixed": ("Payments with a claim number were matched exactly; the rest by brand, oldest claim first.",
                       "Claim number wale payment seedha milaye; baaki brand se, purana claim pehle.",
                       "क्लेम नंबर वाले पेमेंट सीधे मिलाए; बाकी ब्रांड से, पुराना क्लेम पहले।"),
    "how_note_none": ("No payments file, so all claims are counted as not paid.",
                      "Payment ki file nahi thi, toh saare claims baaki maane.",
                      "पेमेंट की फ़ाइल नहीं थी, तो सारे क्लेम बाकी माने।"),

    # excel download headers
    "c_claim": ("Claim no", "Claim no", "क्लेम नंबर"),
    "c_brand": ("Brand", "Company", "कंपनी"),
    "c_type": ("Type", "Type", "प्रकार"),
    "c_status": ("Status", "Status", "स्थिति"),
    "c_claimed": ("Claimed ₹", "Claim ₹", "क्लेम ₹"),
    "c_paid": ("Received ₹", "Mila ₹", "मिला ₹"),
    "c_due": ("Still due ₹", "Baaki ₹", "बाकी ₹"),
    "c_date": ("Claim date", "Claim date", "क्लेम तारीख"),
    "c_days": ("Days waiting", "Kitne din se", "कितने दिन से"),
    "s_pending": ("Not paid", "Nahi mila", "नहीं मिला"),
    "s_short": ("Paid less", "Kam mila", "कम मिला"),
    "t_Scheme": ("Scheme", "Scheme", "स्कीम"),
    "t_Expiry": ("Expiry", "Expiry", "एक्सपायरी"),
    "t_Damage": ("Damage", "Damage", "डैमेज"),
    "t_Price drop": ("Price drop", "Rate kam", "रेट कम"),
    "t_Other": ("Other", "Other", "अन्य"),

    # WhatsApp reminder to the brand
    "wa_claims": ("Hello, a reminder about our pending claims with {b}: {n} claims, total {x}, "
                  "oldest from {date}. Claim nos: {ids}. Please share the settlement status. Thank you.",
                  "Namaste, {b} ke hamare pending claims ka reminder: {n} claims, total {x}, "
                  "sabse purana {date} ka. Claim no: {ids}. Kripya settlement ka status batayein. Dhanyavaad.",
                  "नमस्ते, {b} के हमारे बाकी क्लेम का रिमाइंडर: {n} क्लेम, कुल {x}, "
                  "सबसे पुराना {date} का। क्लेम नंबर: {ids}। कृपया सेटलमेंट की स्थिति बताएं। धन्यवाद।"),
    "wa_stock": ("Hello, {n} cases of {b} stock worth {x} are not selling in our market. "
                 "Please arrange a return or a scheme to clear this stock. Thank you.",
                 "Namaste, {b} ka {n} cases maal ({x}) hamare market mein bik nahi raha. "
                 "Kripya maal wapas lene ya scheme dene ka intezaam karein. Dhanyavaad.",
                 "नमस्ते, {b} का {n} केस माल ({x}) हमारे बाज़ार में बिक नहीं रहा। "
                 "कृपया माल वापस लेने या स्कीम देने की व्यवस्था करें। धन्यवाद।"),
    "wa_contact": ("Hi, I checked my files on {app}. {x} is stuck with brands. I'd like help getting it back.",
                   "Hi, maine {app} pe apni files check ki. {x} brands ke paas phansa hai. Wapas laane mein madad chahiye.",
                   "नमस्ते, मैंने {app} पर अपनी फ़ाइलें जांचीं। {x} कंपनियों के पास फंसा है। वापस लाने में मदद चाहिए।"),
}


def t(key, lang, **kw):
    val = T.get(key)
    if val is None:
        return key
    text = val[_IDX[lang]]
    return text.format(app=APP_NAME, **kw) if (kw or "{app}" in text) else text


def money(x, lang="en"):
    """₹ with Indian style: 6,25,638 ; big numbers as lakh / crore."""
    x = float(x or 0)
    if abs(x) >= 1e7:
        return f"₹{x / 1e7:.2f} " + ("crore" if lang != "hi" else "करोड़")
    if abs(x) >= 1e5:
        return f"₹{x / 1e5:.2f} " + ("lakh" if lang != "hi" else "लाख")
    s = f"{abs(round(x)):,.0f}"
    return ("-" if x < 0 else "") + "₹" + s

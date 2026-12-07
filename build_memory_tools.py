import json
import re
import unicodedata

# Load translation cache if available
try:
    with open('translation_cache.json', 'r', encoding='utf-8') as f:
        TRANS_CACHE = json.load(f)
except Exception:
    TRANS_CACHE = {}

with open('listening.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

core = None
for line in html_content.splitlines():
    if line.startswith('const CORE = '):
        raw = line[len('const CORE = '):].strip()
        if raw.endswith(';'):
            raw = raw[:-1]
        core = json.loads(raw)
        break

assert core is not None, "Could not find const CORE in listening.html"

answers = core['answers']
scripts = core['scripts']
questions = core.get('questions', {})

STOP = {
    'the','a','an','is','are','was','were','to','of','in','on','at','for','with','by','from',
    'it','he','she','they','we','you','i','his','her','their','our','my','be','will','can',
    'do','does','did','have','has','had','not','no','and','or','but','this','that','these',
    'those','some','any','about','as','if','so','just','very','there','here','would','could',
    'should','been','being','into','out','up','down','off','over','man','woman','narrator',
    'speaker','host','following','conversation','talk','announcement','report','question',
    'refer','please','well','yes','oh','okay','sure','right','thank','thanks','hello','hi',
    'good','today','now','then','also','too','much','many',
    'more','most','other','another','get','got','go','going','make','take','want',
    'need','know','think','like','see','look','come','give','put','tell','say','said','ask',
    'use','find','work','new','first','last','next','time','day','way','thing','people','person',
    'mr','mrs','ms','dr','miss','sir','madam','s','re','ll','ve','t','m','d','excuse','me',
    'um','uh','pm','am','him','her','them','us'
}

NUM_MAP = {
    'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6',
    'seven':'7','eight':'8','nine':'9','ten':'10','eleven':'11','twelve':'12',
    'thirteen':'13','fourteen':'14','fifteen':'15','sixteen':'16','seventeen':'17',
    'eighteen':'18','nineteen':'19','twenty':'20','thirty':'30','forty':'40',
    'fifty':'50','sixty':'60','hundred':'100','half':'30','quarter':'15',
    'first':'1st','second':'2nd','third':'3rd','fourth':'4th','fifth':'5th'
}

SYN_MAP = {
    'complimentary': ['free', 'no charge', 'free of charge'],
    'purchase': ['buy', 'bought', 'purchasing'],
    'buy': ['purchase', 'purchasing', 'bought'],
    'malfunction': ['broken', 'trouble', 'stopped working', 'not working', 'out of order', 'problem'],
    'broken': ['malfunction', 'trouble', 'stopped working', 'not working', 'repair', 'fix'],
    'repair': ['fix', 'repairs', 'repairmen', 'maintenance', 'mechanic', 'trouble'],
    'relocate': ['move', 'moving', 'new location', 'new building', 'moved'],
    'postpone': ['put off', 'delay', 'delayed', 'reschedule', 'until', 'later'],
    'reschedule': ['put off', 'postpone', 'delay', 'change the date', 'another time'],
    'beverage': ['drinks', 'coffee', 'tea', 'water', 'refreshing'],
    'refreshments': ['drinks', 'coffee', 'snacks', 'food'],
    'vehicle': ['car', 'truck', 'van', 'automobile', 'vehicles'],
    'automobile': ['car', 'auto', 'vehicle', 'truck', 'van'],
    'car': ['auto', 'vehicle', 'automobile', 'garage', 'driving', 'drive'],
    'components': ['parts', 'auto parts', 'equipment'],
    'personnel': ['human resources', 'hr', 'hiring', 'staff', 'employees'],
    'workers': ['workforce', 'staff', 'employees', 'hired'],
    'employees': ['staff', 'workers', 'workforce', 'personnel'],
    'employer': ['company', 'firm', 'corporation'],
    'electricity': ['power', 'power outages', 'lights', 'blackout'],
    'windy': ['wind', 'winds', 'high winds', 'breeze'],
    'rainy': ['rain', 'raining', 'inches of rain', 'storm'],
    'snowy': ['snow', 'blizzard', 'snowstorm'],
    'cold': ['freezing', 'winter', 'chilly', 'snow', 'heating'],
    'concert': ['band', 'jazz band', 'singers', 'music', 'orchestra', 'symphony', 'performances'],
    'music': ['band', 'jazz', 'singers', 'concert', 'song', 'orchestra'],
    'operator': ['connect', 'hold the line', 'put you through', 'extension', 'switchboard', 'bell direct'],
    'telephone': ['call', 'calling', 'phone', 'line', 'connect', 'put you through'],
    'phone': ['give me a call', 'call me', 'call afterwards', 'telephone'],
    'convention': ['symposium', 'conference', 'exhibition', 'expo', 'meeting'],
    'center': ['hall', 'symposium', 'conference'],
    'restaurant': ['dinner', 'lunch', 'meal', 'menu', 'table', 'waiter', 'reservations', 'steak', 'eat', 'kitchen'],
    'grocery': ['groceries', 'produce', 'express lanes', 'store', 'beef', 'market', 'shoppers'],
    'supermarket': ['groceries', 'express lanes', 'store', 'aisle', 'shoppers'],
    'professor': ['class', 'course', 'textbook', 'students', 'university', 'lecture', 'exam'],
    'teacher': ['class', 'course', 'students', 'school', 'teach'],
    'weather': ['rain', 'sunny', 'temperature', 'winds', 'forecast', 'skies', 'storm', 'blizzard'],
    'forecaster': ['weather report', 'temperature', 'skies', 'winds', 'rain'],
    'sports': ['soccer', 'tournament', 'stadium', 'game', 'team', 'athletic'],
    'hotel': ['nights', 'staying', 'room', 'reservation', 'front desk', 'check-in', 'lobby'],
    'bank': ['cash', 'check', 'account', 'deposit', 'teller', 'branch', 'loan'],
    'hospital': ['doctor', 'dr.', 'patient', 'nurse', 'nursing', 'clinic', 'medical', 'medicine', 'prescription'],
    'clinic': ['doctor', 'dr.', 'patient', 'appointment', 'medical', 'checkup'],
    'location': ['where', 'shelf', 'floor', 'room', 'building', 'street', 'address', 'section'],
    'application': ['resume', 'applied', 'apply', 'position', 'hired', 'interview', 'applicants'],
    'follow': ['sent in', 'recently', 'status', 'hired yet'],
    'evening': ["five o'clock", '5:00', 'p.m.', 'tonight', 'night', 'dinner'],
    'morning': ['a.m.', 'early', 'breakfast', 'by morning', 'tomorrow morning'],
    'tomorrow': ['by morning', 'tomorrow morning', 'next day'],
    'afternoon': ['noon', 'p.m.', 'lunch', 'after lunch'],
    'later': ['pay me later', 'afterwards'],
    'money': ['wallet', 'dollars', 'pay', 'cash', 'bill', 'cost', 'price', 'fee'],
    'bill': ['pay', 'lunch', 'invoice', 'charge', 'amount'],
    'discount': ['percent off', 'marked down', 'half price', 'sale', 'reduced'],
    'half': ['50 percent', 'half price'],
    'advertisement': ['ad', 'commercial', 'special offer', 'limited time', 'call us today', 'visit us'],
    'announcement': ['attention', 'passengers', 'please note', 'announce', 'welcome everyone'],
    'tour': ['guide', 'bus', 'visit', 'stop', 'attractions', 'sightseeing', 'monument'],
    'guide': ['tour', 'showing you', 'attractions', 'visit'],
    'attire': ['clothes', 'suit', 'dress', 'wear', 'worn', 'hardhats', 'boots', 'jacket'],
    'clothing': ['clothes', 'wear', 'shirt', 'coat', 'suit', 'size'],
    'luggage': ['baggage', 'suitcases', 'bags', 'carry-on'],
    'baggage': ['luggage', 'suitcases', 'bags'],
    'flight': ['airplane', 'plane', 'airport', 'boarding', 'gate', 'runways', 'airline'],
    'airport': ['flight', 'gate', 'boarding', 'runways', 'terminal', 'airline'],
    'train': ['tracks', 'station', 'platform', 'subway', 'rail'],
    'schedule': ['time', 'calendar', 'date', 'appointment', 'available'],
    'promotion': ['promoted', 'new position', 'opportunity'],
    'colleagues': ['coworkers', 'office', 'department', 'meeting'],
    'coworkers': ['colleagues', 'office', 'staff', 'department'],
    'assistant': ['secretary', 'help', 'front desk'],
    'secretary': ['assistant', 'typed', 'typing', 'messages'],
    'library': ['books', 'borrow', 'return', 'reading', 'librarian'],
    'theater': ['show', 'play', 'stage', 'audience', 'tickets', 'performance'],
    'meeting': ['conference', 'discuss', 'agenda', 'boardroom', 'room'],
    'fee': ['dollars', 'cost', 'charge', 'price', 'pay'],
    'cost': ['dollars', 'price', 'charge', 'expensive', 'budget', 'fee'],
    'annual': ['yearly', 'every year', 'year'],
    'monthly': ['every month', 'month'],
    'weekly': ['every week', 'week'],
    'math': ['algebra', 'advanced algebra', 'calculus', 'mathematics'],
    'two': ['midterm and a final', 'both', 'couple'],
    'five': ['special midnight showing'],
    'write': ['sign', 'sign the back'],
    'name': ['sign', 'signature'],
    'sit': ['return to your seats', 'seat', 'seated'],
    'happy': ['glad', 'so glad', 'pleased', 'thrilled', 'excited'],
    'employment': ['out of work', 'find the right job', 'jobs corps'],
    '0': ['no fee', 'free of charge', 'free', 'no charge'],
    'relative': ['nephew', 'niece', 'uncle', 'aunt', 'cousin', 'brother', 'sister'],
    'drinks': ['cocktails', 'beverages', 'refreshing drinks', 'coffee', 'tea'],
    'beverages': ['refreshing drinks', 'drinks', 'cocktails', 'coffee', 'tea', 'complimentary beverages'],
    'wrap': ['gift-wrapped', 'wrapped'],
    'jewelry': ['necklace', 'ring', 'bracelet', 'diamond', 'gold', 'silver'],
    'body': ['paint job', 'van', 'dent'],
    'auto': ['van', 'truck', 'car', 'oil change', 'auto parts'],
    'yesterday': ['a day late', 'day late'],
    'thirty': ['half an hour', '30'],
    'twenty': ['two decades', '20'],
    'intermission': ['ten-minute break', 'break in between'],
    'performers': ['famous singers', 'accompanied by', 'singers'],
    'caterer': ['gourmet food service', 'special meals', 'vegetarian meals', 'catering'],
    'actor': ['starred in', 'broadway plays', 'role'],
    'homeowners': ['heating bills', 'your home cold', 'place of residence'],
    'playwright': ['first performance', 'theater', 'main stage', 'writer'],
    'postponement': ['pushed back', 'postponed', 'delayed', 'rescheduled'],
    'drivers': ['traffic report', 'highway', 'bumper to bumper', 'lane', 'road'],
    'overturned': ['turned over', 'rolled over', 'spillage'],
    'alternative': ['another road', 'other route', 'detour', 'avoid'],
    'relocation': ['decided to move', 'move to', 'new site', 'suitable location'],
    'share': ['express their opinions', 'give their opinions', 'inquiries'],
    'thoughts': ['opinions'],
    'washing': ['doing the laundry', 'laundry'],
    'clothes': ['laundry', 'garments'],
    'boat': ['board a ship', 'ship', 'ferry', 'cruise'],
    'afford': ['busy', 'workload', 'time'],
    'incentive': ['opportunity for promotion', 'reward', 'bonus'],
    'chilly': ['unseasonably cool', 'cool and windy', 'cold'],
    'employ': ['hire', 'new jobs', 'create jobs', 'expand workforce', 'recruit'],
}

DOMAIN_CLUES = [
    (['wallet','menu','order','lunch','dinner','meal','table','reservations','waiter','delicious','tip','bar','food','chef','eat'], 'nhà hàng / ăn uống'),
    (['flight','boarding','gate','delay','luggage','passenger','airline','plane','airport','ticket','baggage','seatbelt','runways'], 'sân bay / chuyến bay'),
    (['train','platform','track','tracks','station','express','conductor','rail','subway','commuter'], 'tàu hỏa / nhà ga'),
    (['prescription','symptom','doctor','patient','clinic','hospital','medicine','dentist','appointment','sick','pain','pharmacy','nursing','medical'], 'bệnh viện / phòng khám'),
    (['account','deposit','withdraw','balance','transfer','bank','teller','loan','check','credit','cash'], 'ngân hàng / tài chính'),
    (['check-in','room key','reservation','front desk','hotel','nights','lobby','guest','stay','suite'], 'khách sạn'),
    (['agenda','memo','report','conference','presentation','office','meeting','boss','secretary','colleague','desk','department','budget','client','project'], 'văn phòng / công ty'),
    (['engine','car','oil','brake','repair','tire','auto','mechanic','garage','driver','parking','traffic','highway'], 'xe cộ / giao thông'),
    (['borrow','library','librarian','book','shelves','author','chapter','read','reading','magazine','newspaper','article','press','reporter','journalist'], 'sách báo / thư viện'),
    (['groceries','produce','cart','aisle','cash register','discount','sale','store','shop','shoppers','express lanes','price','purchase','beef','fruit','vegetables','supermarket','customer'], 'siêu thị / mua sắm'),
    (['weather','rain','sunny','temperature','storm','cloud','blizzard','snow','wind','winds','forecast','skies','degrees'], 'thời tiết'),
    (['class','course','textbook','university','student','students','professor','lecture','exam','test','assignment','semester','math','school','campus'], 'trường học / lớp học'),
    (['tour','museum','monument','guide','history','visit','bus driver','stop','excursion','gallery','art','paint','exhibit','attractions'], 'du lịch / bảo tàng'),
    (['theater','movie','show','shows','concert','tickets','auditorium','stage','stadium','soccer','game','sports','tournament','play','band','singers'], 'giải trí / sự kiện'),
    (['paint','walls','rug','carpet','furniture','house','architect','remodel','renovate','building','floor','elevator','escalator'], 'nhà cửa / sửa sang'),
    (['phone','call','line','message','extension','switchboard','press','voicemail','operator','connect','put you through'], 'điện thoại / tổng đài'),
    (['hire','resume','interview','position','job','salary','staff','employee','training','company','applicant','applicants','hired'], 'tuyển dụng / nhân sự'),
    (['post','package','mail','envelope','stamp','shipping','deliver','delivery','courier','box','warehouse'], 'bưu kiện / giao hàng'),
]

BOILERPLATE_SENTS = {
    'excuse me.', 'hi.', 'hello.', 'good morning.', 'good afternoon.', 'good evening.',
    'may i have your attention, please?', 'may i have your attention please?',
    "can i have everyone's attention please?", "can i have everyone's attention, please?",
    'thank you.', 'thanks.'
}

def norm_text(s):
    if not s:
        return ''
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return s

def tokenize(s):
    return re.findall(r"[a-z0-9]+(?::[0-9]+)?", norm_text(s).lower())

def clean_group_script_display(grp):
    """Clean PDF artifacts and format speaker turns cleanly for display & matching."""
    if not grp:
        return ''
    lines = []
    for ln in grp.splitlines():
        ls = ln.strip()
        if not ls:
            continue
        # Drop standalone page numbers and PART / Directions headers
        if re.match(r'^\d{1,2}$', ls):
            continue
        if re.match(r'^PART\s+\d+\b.*$', ls, re.I):
            continue
        if re.match(r'^Directions?:.*$', ls, re.I):
            continue
        lines.append(ls)

    t = ' '.join(lines)
    # Strip leading "Questions X-Y refer to the following conversation/talk/..."
    t = re.sub(
        r'^\s*(?:questions?\s+\d+(?:\s*(?:through|-|to)\s*\d+)?\s+)?(?:refer\s+)?to\s+the\s+following\s+(?:[a-z-]+\s+){0,4}?(?:conversation|talk|announcement|report|message|advertisement|tour|broadcast|instructions|excerpt|speech|recording|interview|introduction(?:\s+to\s+a\s+television\s+interview)?)[\.:]?\s*',
        '', t, flags=re.I
    )
    # Strip trailing PART headers if inline
    t = re.sub(r'\s*PART\s+\d+\s*:?\s*[A-Z\s]*$', '', t)
    # Fix OCR merged numbers & typos
    t = re.sub(r'\b411\s+went\b', 'I went', t)
    t = re.sub(r'\bto(\d{2,3})\s+welcome\b', 'to welcome', t, flags=re.I)
    t = re.sub(r'\b(items)\s+\d{1,2}\s+(can)\b', r'\1 \2', t)
    t = re.sub(r'\b(seats)\s+\d{1,2}\s+(now)\b', r'\1 \2', t)
    t = re.sub(r'\bPm\s+calling\b', "I'm calling", t)
    t = re.sub(r'\bAtter\s+months\b', 'After months', t)
    t = re.sub(r'\bRorida\b', 'Florida', t)
    t = re.sub(r'\bE\s*sther\b|Ẹsther', 'Esther', t)
    t = re.sub(r'\s+', ' ', t).strip()
    # Format each speaker turn onto its own line
    t = re.sub(r'(?<!^)\s+((?:Man|Woman|Narrator|Host|Speaker\s*\d*|M\d*|W\d*):)', r'\n\1', t)
    return t

def clean_group_script(grp):
    return re.sub(r'\s+', ' ', clean_group_script_display(grp)).strip()

def split_sentences(text):
    protected = re.sub(r'\b(Mr|Mrs|Ms|Dr|St|Jr|Sr)\.', r'\1<DOT>', text)
    protected = re.sub(r'\b([ap])\.m\.', r'\1<DOT>m<DOT>', protected, flags=re.I)
    sents = [s.replace('<DOT>', '.').strip() for s in re.split(r'(?<=[.!?])\s+', protected) if s.strip()]
    meaningful = [
        s for s in sents
        if norm_text(re.sub(r'^(?:M|W|M1|M2|W1|W2|Man|Woman|Narrator|Host|Speaker\s*\d*):\s*', '', s, flags=re.I)).lower() not in BOILERPLATE_SENTS
    ]
    return meaningful if meaningful else sents

def extract_p1_trigger(ca_text, e_text):
    m = re.search(r'🔑 KEYWORD NHẬN DIỆN:\s*"([^"]+)"', e_text or '')
    if m:
        return m.group(1)
    s = re.sub(r"^(He's|She's|They're|He is|She is|They are|The man is|The woman is|There is a|There are|The)\s+", '', norm_text(ca_text), flags=re.I).strip('.')
    return s

def extract_p2_trigger(q_text, ca, ca_text, opts):
    q_norm = norm_text(q_text).strip()
    words_q = q_norm.split() if q_norm else []
    raw_first = words_q[0].lower() if words_q else ''
    first_base = re.sub(r"'(?:s|re|ll|d|ve)$", '', raw_first)
    first_clean = re.sub(r"[^a-z']", '', first_base)
    two_words = ' '.join(re.sub(r'[^a-z]', '', w.lower()) for w in words_q[:2]) if len(words_q) >= 2 else first_clean

    wh_map = {
        'when': 'WHEN (Khi nào)',
        'where': 'WHERE (Ở đâu)',
        'who': 'WHO (Ai)',
        'whose': 'WHOSE (Của ai)',
        'why': 'WHY (Tại sao)',
        'what': 'WHAT (Cái gì)',
        'which': 'WHICH (Cái nào)',
        'how': 'HOW (Cách thức)'
    }
    yn_set = {
        'do','does','did','is','are','was','were','have','has','had',
        'can','could','would','will','should','shall','may','might',
        "don't","doesn't","didn't","isn't","aren't","wasn't","weren't",
        "haven't","hasn't","hadn't","can't","couldn't","wouldn't","won't","shouldn't"
    }

    # Check indirect Wh- questions ("Do you know whose/what/where/when/who/why/how...", "Can you tell me where...")
    ind_m = re.match(r'^(?:do you know|can you tell me)\s+(whose|what time|what|where|when|who|why|how long|how often|how many|how much|how)\b', q_norm, re.I)
    if ind_m:
        wh_key = ind_m.group(1).lower()
        if wh_key in ['how long', 'how often', 'how many', 'how much', 'what time']:
            q_label = f'Hỏi gián tiếp "{wh_key.upper()}"'
        else:
            q_label = f'Hỏi gián tiếp {wh_map.get(wh_key, wh_key.upper())}'
        is_wh = True
    elif two_words in ['how long', 'how often', 'how many', 'how much', 'how far', 'what time']:
        q_label = f'Đầu câu "{two_words.upper()}"'
        is_wh = True
    elif first_clean in wh_map:
        q_label = f'Đầu câu {wh_map[first_clean]}'
        is_wh = True
    elif first_clean in yn_set:
        disp_first = words_q[0].rstrip('?.,')
        q_label = f'Câu Yes/No ("{disp_first}...")'
        is_wh = False
    else:
        swords = [w for w in re.findall(r"[a-zA-Z']+", q_norm) if w.lower() not in STOP and len(w) > 2]
        q_label = 'Câu nói có từ: "' + ', '.join(swords[:3]) + '"' if swords else 'Câu trần thuật'
        is_wh = False

    a_clue = ca_text.strip()

    traps = []
    q_tokens = [w for w in tokenize(q_norm) if w not in STOP and len(w) >= 4]
    for k, v in (opts or {}).items():
        if k == ca or not v:
            continue
        v_norm = norm_text(v).lower()
        if is_wh and re.match(r'^(yes|no)\b', v_norm):
            traps.append(f'Loại {k} (bẫy Yes/No)')
            continue
        v_tokens = [w for w in tokenize(v_norm) if w not in STOP and len(w) >= 4]
        matched_rep = None
        matched_sim = None
        for qt in q_tokens:
            for vt in v_tokens:
                if qt == vt:
                    matched_rep = vt
                    break
                elif qt[:4] == vt[:4] or (len(qt) >= 5 and len(vt) >= 5 and (qt in vt or vt in qt)):
                    matched_sim = (qt, vt)
            if matched_rep:
                break
        if matched_rep:
            traps.append(f'Loại {k} (lặp "{matched_rep}")')
        elif matched_sim:
            traps.append(f'Loại {k} (bẫy gần âm "{matched_sim[0]}/{matched_sim[1]}")')
    trap_str = ' · '.join(traps[:2])
    return q_label, a_clue, trap_str

def stem_match(w, s_tokens):
    if w in s_tokens:
        return w
    if len(w) >= 4:
        for st in s_tokens:
            if st == w + 's' or st == w + 'es' or st == w + 'ed' or st == w + 'ing' or st == w + 'd':
                return st
            if w == st + 's' or w == st + 'es' or w == st + 'ed' or w == st + 'ing' or w == st + 'd':
                return st
            if w.endswith('ies') and st == w[:-3] + 'y':
                return st
            if st.endswith('ies') and w == st[:-3] + 'y':
                return st
    return None

def detect_distractor_trap(sents, best_sent, ca, all_opts):
    """Detect if a wrong option's exact key word/number appears in an earlier/different sentence (like '11' in T1 Q70)."""
    if not all_opts or not best_sent:
        return ''
    lmap = {'A':0,'B':1,'C':2,'D':3}
    best_idx = -1
    for i, s in enumerate(sents):
        if s == best_sent:
            best_idx = i
            break
    # Check if contrast signal exists in best_sent or between sentences
    best_low = norm_text(best_sent).lower()
    has_contrast = any(sig in best_low for sig in ['but ', 'however', 'actually', 'instead', "let's make it", 'no,'])
    letters = ['A','B','C','D']
    for i, opt in enumerate(all_opts):
        if i == lmap.get(ca, -1) or not opt:
            continue
        opt_toks = [w for w in tokenize(opt) if w not in STOP]
        for ot in opt_toks:
            # Check numbers/times like 11:00 -> 11
            check_toks = [ot]
            if ':' in ot:
                check_toks.append(ot.split(':')[0])
            for idx, s in enumerate(sents):
                if s == best_sent:
                    continue
                s_toks = set(tokenize(s))
                for ct in check_toks:
                    if (ct in s_toks) and (len(ct) >= 3 or ct.isdigit()):
                        if idx < best_idx and has_contrast:
                            return f'Phương án {letters[i]} ("{opt.strip()}") là bẫy nhắc trước khi nhân vật đổi ý/đính chính!'
                        elif idx < best_idx:
                            return f'Cẩn thận bẫy {letters[i]} ("{opt.strip()}") được nhắc ở câu khác.'
    return ''

def extract_p34_trigger(q_int, q_text, ca, ca_text, all_opts, grp):
    clean_grp = clean_group_script(grp)
    sents = split_sentences(clean_grp)
    pos = (q_int - 41) % 3  # 0: start, 1: middle, 2: end

    lmap = {'A':0,'B':1,'C':2,'D':3}
    other_words = set()
    for i, opt in enumerate(all_opts or []):
        if i != lmap.get(ca, -1) and opt:
            other_words.update(tokenize(opt))

    raw_awords = tokenize(ca_text)
    awords = [w for w in raw_awords if w not in STOP and len(w) >= 2]
    if not awords and raw_awords:
        awords = raw_awords

    # Pass 1: Direct word / number / valid inflection match
    best_sent = ''
    best_hits = []
    best_weight = 0
    for idx, sent in enumerate(sents):
        s_low = norm_text(sent).lower()
        s_tokens = set(tokenize(sent))
        hits = []
        weight = 0
        for w in awords:
            # Avoid noun "cell phone bill" matching verb "Phone him" when answer is ['phone']
            if w == 'phone' and ('phone bill' in s_low or 'phone company' in s_low):
                continue
            uniq_bonus = 4 if w not in other_words else 1
            m_tok = stem_match(w, s_tokens)
            if m_tok:
                hits.append(m_tok)
                weight += (3 if len(w) >= 4 else 2) * uniq_bonus
            elif w in NUM_MAP and NUM_MAP[w] in s_tokens:
                hits.append(NUM_MAP[w])
                weight += 3 * uniq_bonus
            elif w in NUM_MAP.values():
                for nw, dg in NUM_MAP.items():
                    if w == dg and nw in s_tokens:
                        hits.append(nw)
                        weight += 3 * uniq_bonus
            elif ':' in w:
                hh = w.split(':')[0]
                for nw, dg in NUM_MAP.items():
                    if hh == dg and nw in s_tokens:
                        hits.append(nw + " o'clock" if "o'clock" in s_low else nw)
                        weight += 3 * uniq_bonus
        if weight > 0 and len(sents) >= 3:
            expected_idx = (pos / 2.0) * (len(sents) - 1)
            if abs(idx - expected_idx) <= 1.2:
                weight += 1
        if weight > best_weight:
            best_weight = weight
            best_hits = hits
            best_sent = sent

    if best_hits:
        uniq_hits = list(dict.fromkeys(best_hits))[:4]
        trap = detect_distractor_trap(sents, best_sent, ca, all_opts)
        return {
            'mode': 'direct',
            'hear': ', '.join(uniq_hits),
            'sent': best_sent[:160] + ('...' if len(best_sent) > 160 else ''),
            'trap': trap
        }

    # Pass 2: Synonym / Paraphrase map match
    syn_hits = []
    syn_sent = ''
    syn_score = 0
    for idx, sent in enumerate(sents):
        s_low = norm_text(sent).lower()
        s_tokens = set(tokenize(sent))
        cur_hits = []
        cur_score = 0
        for w in awords:
            cands = SYN_MAP.get(w, [])
            for c in cands:
                if ' ' in c:
                    if c in s_low:
                        cur_hits.append(c)
                        cur_score += 4
                else:
                    if c in s_tokens or stem_match(c, s_tokens):
                        cur_hits.append(c)
                        cur_score += 3
        if cur_score > 0 and len(sents) >= 3:
            expected_idx = (pos / 2.0) * (len(sents) - 1)
            if abs(idx - expected_idx) <= 1.2:
                cur_score += 1
        if cur_score > syn_score:
            syn_score = cur_score
            syn_hits = cur_hits
            syn_sent = sent

    if syn_hits:
        trap = detect_distractor_trap(sents, syn_sent, ca, all_opts)
        return {
            'mode': 'para',
            'hear': ', '.join(list(dict.fromkeys(syn_hits))[:4]),
            'sent': syn_sent[:160] + ('...' if len(syn_sent) > 160 else ''),
            'trap': trap
        }

    # Pass 3: Question keywords + timeline 1-2-3
    q_words = [w for w in tokenize(q_text) if w not in STOP and len(w) >= 3 and w not in {
        'where','when','what','who','why','how','which','speakers','speaker','talking',
        'discussing','man','woman','probably','likely','mostly','announcement','conversation',
        'talk','does','will','would','did','can','mean','following','type','kind'
    }]
    best_q_sent = ''
    best_q_score = 0
    for idx, sent in enumerate(sents):
        s_tokens = set(tokenize(sent))
        score = sum(3 for w in q_words if stem_match(w, s_tokens))
        if score > 0 and len(sents) >= 3:
            expected_idx = (pos / 2.0) * (len(sents) - 1)
            if abs(idx - expected_idx) <= 1.2:
                score += 1
        if score > best_q_score:
            best_q_score = score
            best_q_sent = sent

    grp_low = norm_text(clean_grp).lower()
    found_clues = []
    for clue_words, label in DOMAIN_CLUES:
        matched = [cw for cw in clue_words if re.search(r'\b' + re.escape(cw) + r'\b', grp_low)]
        if len(matched) >= 2 and len(matched) > len(found_clues):
            found_clues = matched[:4]

    if best_q_sent:
        cwords = [w for w in re.findall(r"[a-zA-Z0-9']+", norm_text(best_q_sent)) if w.lower() not in STOP and len(w) > 2]
        hear_str = ', '.join(list(dict.fromkeys(cwords))[:4])
        if hear_str:
            return {
                'mode': 'para',
                'hear': hear_str,
                'sent': best_q_sent[:160] + ('...' if len(best_q_sent) > 160 else ''),
                'trap': ''
            }

    if found_clues:
        clue_sent = ''
        best_c = 0
        for idx, sent in enumerate(sents):
            sl = norm_text(sent).lower()
            sc = sum(1 for cw in found_clues if cw in sl)
            if sc > best_c:
                best_c = sc
                clue_sent = sent
        return {
            'mode': 'para',
            'hear': ', '.join(found_clues[:4]),
            'sent': (clue_sent or clean_grp)[:160],
            'trap': ''
        }

    if sents:
        target_idx = min(len(sents) - 1, round((pos / 2.0) * (len(sents) - 1)))
        pick_s = sents[target_idx]
    else:
        pick_s = clean_grp[:150]
    cwords = [w for w in re.findall(r"[a-zA-Z0-9']+", norm_text(pick_s)) if w.lower() not in STOP and len(w) > 2]
    if not cwords:
        cwords = tokenize(pick_s)[:4]
    return {
        'mode': 'para',
        'hear': ', '.join(list(dict.fromkeys(cwords))[:4]) or 'nghe ý chính đoạn thoại',
        'sent': pick_s[:160] + ('...' if len(pick_s) > 160 else ''),
        'trap': ''
    }

def extract_expl_info(e_text):
    if not e_text:
        return "", "", ""
    ans_trans = ""
    q_trans = ""
    kw = ""
    lines = e_text.split('\n')
    mode = None
    for l in lines:
        ls = l.strip()
        if ls.startswith('🎧 Câu hỏi:') or ls.startswith('❓ Câu hỏi:'):
            mode = 'q'
        elif ls.startswith('📌 Đáp án đúng:'):
            mode = 'a'
        elif ls.startswith('→ Dịch:'):
            tr = ls.replace('→ Dịch:', '').strip().strip('"')
            if mode == 'q' and not q_trans:
                q_trans = tr
            elif mode == 'a' and not ans_trans:
                ans_trans = tr
        elif '🔑' in ls:
            kw = re.sub(r'^🔑[^:]+:\s*', '', ls).strip().strip('"')
        elif '🎙️ Câu chốt' in ls and not kw:
            kw = re.sub(r'^🎙️[^:]+:\s*', '', ls).strip().strip('"')
    return q_trans, ans_trans, kw

def lookup_trans(text):
    if not text:
        return ""
    s = text.strip()
    if s in TRANS_CACHE:
        return TRANS_CACHE[s]
    no_sp = re.sub(r'^(?:Man|Woman|Narrator|Host|Speaker\s*\d*|M\d*|W\d*):\s*', '', s, flags=re.I).strip()
    if no_sp in TRANS_CACHE:
        return TRANS_CACHE[no_sp]
    return ""

# Clean CORE scripts, rebuild MEM_TRIGGERS, and synchronize CORE explanations!
triggers = {}
explanations_out = {}
lmap = {'A':0,'B':1,'C':2,'D':3}
stats = {'p1':0, 'p2':0, 'p34_direct':0, 'p34_para':0, 'p2_fixed':0, 'p34_expl_updated':0}

for t in ['1','2','3','4','5']:
    triggers[t] = {}
    explanations_out[t] = {}
    for q in range(1, 101):
        qs = str(q)
        ca = answers[t].get(qs, '?')
        sd = scripts[t].get(qs, {})
        qd = questions.get(t, {}).get(qs, {})

        # Clean Part 3 & 4 group_script inside CORE directly!
        if q >= 41 and sd.get('group_script'):
            sd['group_script'] = clean_group_script_display(sd['group_script'])

        e_text = (qd.get('e') if qd else None) or sd.get('e', '')
        q_trans, ans_trans, _ = extract_expl_info(e_text)

        if q <= 10:
            ca_text = (sd.get('options') or {}).get(ca, '')
            hear = extract_p1_trigger(ca_text, e_text)
            triggers[t][qs] = {'m': 'p1', 'h': hear}
            stats['p1'] += 1
            explanations_out[t][qs] = sd.get('e', '')

        elif q <= 40:
            q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', '')
            opts = sd.get('options') or {}
            ca_text = opts.get(ca, '')
            q_lbl, a_clue, trap = extract_p2_trigger(q_text, ca, ca_text, opts)
            triggers[t][qs] = {'m': 'p2', 'q': q_lbl, 'h': a_clue, 't': trap}
            stats['p2'] += 1

            # Fix Part 2 truncated question line and indirect Wh- label in sd['e']
            cur_e = sd.get('e', '')
            if cur_e:
                new_e = re.sub(r'^(🎧 Câu (?:hỏi|nói):)\s*"[^"]*"', lambda m: f'{m.group(1)} "{q_text}"', cur_e, count=1)
                if not q_trans or len(q_text) > 35:
                    tr_full = lookup_trans(q_text)
                    if tr_full:
                        new_e = re.sub(r'(^🎧 Câu (?:hỏi|nói):[^\n]*\n\s*→ Dịch:\s*)"[^"]*"', rf'\1"{tr_full}"', new_e, count=1)
                if re.match(r'^(?:do you know|can you tell me)\s+(?:whose|what|where|when|who|why|how)\b', norm_text(q_text), re.I):
                    new_e = new_e.replace(
                        'Đây là câu hỏi Yes/No ➔ Đáp án',
                        'Đây là câu hỏi Wh- gián tiếp (Do you know/Can you tell me + từ để hỏi) ➔ Phải trả lời thông tin cụ thể (loại bẫy Yes/No), đáp án'
                    )
                if new_e != cur_e:
                    sd['e'] = new_e
                    stats['p2_fixed'] += 1
            explanations_out[t][qs] = sd.get('e', '')

        else:
            q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', '')
            all_opts = qd.get('o', []) if qd else []
            ca_text = all_opts[lmap[ca]] if (all_opts and ca in lmap and lmap[ca] < len(all_opts)) else (sd.get('options') or {}).get(ca, '')
            grp = sd.get('group_script', '')
            res = extract_p34_trigger(q, q_text, ca, ca_text, all_opts, grp)
            triggers[t][qs] = {'m': res['mode'], 'h': res['hear'], 's': res['sent']}
            if res['mode'] == 'direct':
                stats['p34_direct'] += 1
            else:
                stats['p34_para'] += 1

            # Rebuild clean, 100%-consistent explanation for Part 3 & 4
            if not q_trans:
                q_trans = lookup_trans(q_text)
            if not ans_trans:
                ans_trans = lookup_trans(ca_text)
            quote_trans = lookup_trans(res['sent'])

            lines_e = [f'❓ Câu hỏi: "{q_text}"']
            if q_trans:
                lines_e.append(f'   → Dịch: "{q_trans}"')
            lines_e.append('')
            lines_e.append(f'📌 Đáp án đúng: {ca} – "{ca_text}"')
            if ans_trans:
                lines_e.append(f'   → Dịch: "{ans_trans}"')
            lines_e.append('')
            lines_e.append(f'🔑 KEYWORD TAI CẦN BẮT: Nghe từ "{res["hear"]}" ➔ Chọn ngay [{ca}]')
            if res['sent']:
                lines_e.append(f'🎙️ Câu chốt trong đoạn băng: "{res["sent"]}"')
                if quote_trans:
                    lines_e.append(f'   → Dịch: "{quote_trans}"')
            if res.get('trap'):
                lines_e.append(f'⚠️ Bẫy cần tránh: {res["trap"]}')
            if res['mode'] == 'direct':
                lines_e.append(f'💡 Lý do chọn: Từ khóa "{res["hear"]}" trong câu chốt khớp trực tiếp với đáp án [{ca}] "{ca_text}".')
            else:
                lines_e.append(f'💡 Lý do chọn: Từ gợi ý "{res["hear"]}" trong đoạn băng suy ra / đồng nghĩa với đáp án [{ca}] "{ca_text}".')

            clean_expl = '\n'.join(lines_e)
            if qd is not None and isinstance(qd, dict):
                qd['e'] = clean_expl
            if sd and sd.get('e'):
                sd['e'] = clean_expl
            explanations_out[t][qs] = clean_expl
            stats['p34_expl_updated'] += 1

print('Sync stats:', stats)

# 1. Save scratch triggers
out_json = r'C:\Users\cn691\.gemini\antigravity\brain\8d48f878-245e-4ff1-a96d-3e3837b5e1a1\scratch\mem_triggers_v2.json'
with open(out_json, 'w', encoding='utf-8') as f:
    json.dump(triggers, f, ensure_ascii=False, separators=(',',':'))

# 2. Save core.json (answers + scripts)
with open('core.json', 'w', encoding='utf-8') as f:
    json.dump({'answers': core['answers'], 'scripts': core['scripts']}, f, ensure_ascii=False, separators=(',',':'))

# 3. Save core_for_expl.json (answers + scripts + questions)
with open('core_for_expl.json', 'w', encoding='utf-8') as f:
    json.dump({'answers': core['answers'], 'scripts': core['scripts'], 'questions': core['questions']}, f, ensure_ascii=False)

# 4. Save explanations.json
with open('explanations.json', 'w', encoding='utf-8') as f:
    json.dump(explanations_out, f, ensure_ascii=False, indent=2)

# 5. Update const CORE and const MEM_TRIGGERS inside listening.html
core_raw = json.dumps(core, ensure_ascii=False, separators=(',',':')).replace('</', r'<\/')
trig_raw = json.dumps(triggers, ensure_ascii=False, separators=(',',':')).replace('</', r'<\/')

out_lines = []
replaced_core = False
replaced_trig = False
for line in html_content.splitlines():
    if line.startswith('const CORE = '):
        out_lines.append(f'const CORE = {core_raw};')
        replaced_core = True
    elif line.startswith('const MEM_TRIGGERS = '):
        out_lines.append(f'const MEM_TRIGGERS = {trig_raw};')
        replaced_trig = True
    else:
        out_lines.append(line)

assert replaced_core and replaced_trig, "Failed to locate CORE or MEM_TRIGGERS lines!"
with open('listening.html', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines) + ('\n' if html_content.endswith('\n') else ''))

# 6. Rebuild BANG_NHO_NHANH_500_CAU.md
def get_item(t_str, q_int):
    q_str = str(q_int)
    ca = answers[t_str].get(q_str, '?')
    sd = scripts[t_str].get(q_str, {})
    qd = questions.get(t_str, {}).get(q_str, {})
    e_text = (qd.get('e') if qd else None) or sd.get('e', '')
    q_trans, ans_trans, _ = extract_expl_info(e_text)

    if q_int <= 10:
        q_text = f"Tranh số {q_int} (Đề {t_str})"
    elif q_int <= 40:
        q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', '')
    else:
        q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', f"Câu {q_int}")

    ans_text = ""
    if qd and qd.get('o') and ca in lmap and lmap[ca] < len(qd['o']):
        ans_text = qd['o'][lmap[ca]]
    if not ans_text and sd.get('options') and ca in sd['options']:
        ans_text = sd['options'][ca]

    return {
        'q': q_int,
        'ca': ca,
        'q_text': q_text.strip(),
        'q_trans': q_trans.strip(),
        'ans_text': ans_text.strip(),
        'ans_trans': ans_trans.strip(),
        'trig': triggers[t_str][q_str]
    }

md_lines = []
md_lines.append("# ⚡ BẢNG MẸO NHỚ NHANH 500 CÂU LISTENING EPT (TRỌN BỘ 5 ĐỀ)")
md_lines.append("")
md_lines.append("> **Bí kíp ôn thi trong 1 tuần (7 ngày) để đạt 7+ điểm (≥ 75/100 câu):**")
md_lines.append("> 1. **50 câu Part 1 (Tranh ảnh):** Nhìn tranh ➔ Bắt đúng **2–3 từ khóa tiếng Anh** (`✅ 9–10/10 câu`).")
md_lines.append("> 2. **300 câu Part 3 & Part 4 (Câu 41–100):** Đề thi **in sẵn câu hỏi & 4 đáp án**. Nghe trúng từ khóa trong cột `👂 Nghe ➔ ✅ Chọn` là khoanh ngay (`✅ 45+/60 câu`).")
md_lines.append("> 3. **150 câu Part 2 (Câu 11–40):** Không in chữ trên đề ➔ Nghe chuẩn **từ đầu câu (`When/Where/Who/Why/How`)** + **câu trả lời chốt**, tránh bẫy lặp từ (`✅ 22+/30 câu`).")
md_lines.append("")
md_lines.append("---")
md_lines.append("")
md_lines.append("## 🖼️ PHẦN A: TỔNG HỢP 50 BỨC TRANH PART 1 (ĐỀ 1 ➔ ĐỀ 5)")
md_lines.append("*Học thuộc 50 dòng này trước tiên để cầm chắc 9–10 câu đầu tiên khi vào phòng thi!*")
md_lines.append("")

for t_str in ['1', '2', '3', '4', '5']:
    md_lines.append(f"### 📌 Part 1 – Practice Test {t_str} (Câu 1–10)")
    md_lines.append("| Câu | Đáp án đúng (Nghe trong băng) | Nghĩa tiếng Việt | 🔑 Từ khóa nhận diện tranh |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(1, 11):
        it = get_item(t_str, q_int)
        md_lines.append(f"| **Câu {q_int}** | **`{it['ca']}`** – **{it['ans_text']}** | {it['ans_trans']} | `{it['trig']['h']}` |")
    md_lines.append("")

md_lines.append("---")
md_lines.append("")
md_lines.append("## 🎯 PHẦN B: BẢNG NHỚ NHANH THEO TỪNG ĐỀ (PART 2, PART 3, PART 4)")
md_lines.append("")

for t_str in ['1', '2', '3', '4', '5']:
    md_lines.append(f"# 📘 PRACTICE TEST {t_str}")
    md_lines.append("")
    ans_grid = []
    for row_start in range(1, 101, 10):
        row_cells = [f"**{q}.{answers[t_str].get(str(q),'?')}**" for q in range(row_start, row_start+10)]
        ans_grid.append(" | ".join(row_cells))
    md_lines.append(f"### 🔑 Bảng đáp án trắc nghiệm nhanh – Đề {t_str}")
    md_lines.append("| " + " | ".join([f"C{i}" for i in range(1, 11)]) + " |")
    md_lines.append("|" + " :---: |"*10)
    for r in ans_grid:
        md_lines.append("| " + r + " |")
    md_lines.append("")

    md_lines.append(f"### 👀 1. Part 3 & Part 4 – Đề {t_str} (Câu 41–100 | CÓ IN CHỮ TRÊN ĐỀ THI)")
    md_lines.append("*Mẹo: Mắt đọc câu hỏi & 4 đáp án ➔ Tai nghe trúng từ khóa cột bên phải là KHOANH NGAY!*")
    md_lines.append("")
    md_lines.append("| Câu | Câu hỏi in trên đề (Question) | Đáp án đúng in trên đề (Answer) | 👂 Nghe từ khóa ➔ ✅ Chọn |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(41, 101):
        it = get_item(t_str, q_int)
        tg = it['trig']
        q_disp = f"**{it['q_text']}**" + (f"<br>*(Dịch: {it['q_trans']})*" if it['q_trans'] else "")
        a_disp = f"**`{it['ca']}`** – **{it['ans_text']}**" + (f"<br>*(Dịch: {it['ans_trans']})*" if it['ans_trans'] else "")
        tag = "🎯 Trùng từ" if tg['m'] == 'direct' else "🧠 Suy luận"
        quote = tg.get('s', '').replace('|', '/')
        kw_disp = f"{tag}: **`{tg['h']}`** ➔ **{it['ca']}**" + (f"<br>*\"{quote}\"*" if quote else "")
        md_lines.append(f"| **{q_int}** | {q_disp} | {a_disp} | {kw_disp} |")
    md_lines.append("")

    md_lines.append(f"### 🎧 2. Part 2 – Đề {t_str} (Câu 11–40 | HỎI - ĐÁP NGẮN)")
    md_lines.append("*Mẹo: Bắt 1–2 từ đầu câu hỏi ➔ Chọn ngay đáp án đúng và tránh bẫy lặp từ!*")
    md_lines.append("")
    md_lines.append("| Câu | Câu hỏi nghe được (Audio Question) | Đáp án đúng (Correct Response) | 🔑 Mẹo bắt âm & Loại bẫy |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(11, 41):
        it = get_item(t_str, q_int)
        tg = it['trig']
        q_disp = f"**{it['q_text']}**" + (f"<br>*(Dịch: {it['q_trans']})*" if it['q_trans'] else "")
        a_disp = f"**`{it['ca']}`** – **{it['ans_text']}**" + (f"<br>*(Dịch: {it['ans_trans']})*" if it['ans_trans'] else "")
        kw_disp = f"**{tg['q']}** ➔ **`{it['ca']}`**" + (f"<br>⚠️ *{tg['t']}*" if tg.get('t') else "")
        md_lines.append(f"| **{q_int}** | {q_disp} | {a_disp} | {kw_disp} |")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

with open('BANG_NHO_NHANH_500_CAU.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md_lines))

print("All files synced successfully!")

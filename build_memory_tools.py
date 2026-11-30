import json
import re

with open('listening.html', 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith('const CORE = '):
            raw = line[len('const CORE = '):].strip()
            if raw.endswith(';'):
                raw = raw[:-1]
            core = json.loads(raw)
            break

answers = core['answers']
scripts = core['scripts']
questions = core.get('questions', {})

def extract_expl_info(e_text):
    if not e_text:
        return "", "", ""
    # Extract Vietnamese translation of answer: → Dịch: "..."
    ans_trans = ""
    q_trans = ""
    kw = ""
    
    # Find question translation and answer translation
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

def get_item(t_str, q_int):
    q_str = str(q_int)
    ca = answers[t_str].get(q_str, '?')
    sd = scripts[t_str].get(q_str, {})
    qd = questions.get(t_str, {}).get(q_str, {})
    
    e_text = (qd.get('e') if qd else None) or sd.get('e', '')
    q_trans, ans_trans, kw = extract_expl_info(e_text)
    
    # Question text
    if q_int <= 10:
        q_text = f"Tranh số {q_int} (Đề {t_str})"
    elif q_int <= 40:
        q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', '')
    else:
        q_text = (qd.get('q') if qd and qd.get('q') else None) or sd.get('text', f"Câu {q_int}")
        
    # Answer text
    letter_map = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
    ans_text = ""
    if qd and qd.get('o') and ca in letter_map and letter_map[ca] < len(qd['o']):
        ans_text = qd['o'][letter_map[ca]]
    if not ans_text and sd.get('options') and ca in sd['options']:
        ans_text = sd['options'][ca]
        
    return {
        'q': q_int,
        'ca': ca,
        'q_text': q_text.strip(),
        'q_trans': q_trans.strip(),
        'ans_text': ans_text.strip(),
        'ans_trans': ans_trans.strip(),
        'kw': kw.strip()
    }

md_lines = []
md_lines.append("# ⚡ BẢNG MẸO NHỚ NHANH 500 CÂU LISTENING EPT (TRỌN BỘ 5 ĐỀ)")
md_lines.append("")
md_lines.append("> **Bí kíp ôn thi trong 1 tuần (7 ngày):**")
md_lines.append("> 1. **50 câu Part 1 (Tranh ảnh):** Nhìn tranh ➔ Nhớ ngay **2–3 từ khóa tiếng Anh** trong cột Đáp án đúng.")
md_lines.append("> 2. **300 câu Part 3 & Part 4 (Câu 41–100):** Trên đề thi **có in sẵn câu hỏi và 4 đáp án**. Chỉ cần đọc lướt bảng này để **chụp ảnh mặt chữ: `[Câu hỏi]` ➔ `[Đáp án đúng]`**.")
md_lines.append("> 3. **150 câu Part 2 (Câu 11–40):** Không in chữ trên đề ➔ Học kỹ **3 từ đầu câu hỏi (`When/Where/Who/Why...`)** + **Cụm từ đáp án đúng**.")
md_lines.append("")
md_lines.append("---")
md_lines.append("")
md_lines.append("## 🖼️ PHẦN A: TỔNG HỢP 50 BỨC TRANH PART 1 (ĐỀ 1 ➔ ĐỀ 5)")
md_lines.append("*Học thuộc 50 dòng này trước tiên để cầm chắc 10/10 câu đầu tiên khi vào phòng thi!*")
md_lines.append("")

for t_str in ['1', '2', '3', '4', '5']:
    md_lines.append(f"### 📌 Part 1 – Practice Test {t_str} (Câu 1–10)")
    md_lines.append("| Câu | Đáp án đúng (Nghe trong băng) | Nghĩa tiếng Việt | 🔑 Từ khóa nhận diện tranh |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(1, 11):
        it = get_item(t_str, q_int)
        md_lines.append(f"| **Câu {q_int}** | **`{it['ca']}`** – **{it['ans_text']}** | {it['ans_trans']} | `{it['kw']}` |")
    md_lines.append("")

md_lines.append("---")
md_lines.append("")
md_lines.append("## 🎯 PHẦN B: BẢNG NHỚ NHANH THEO TỪNG ĐỀ (PART 2, PART 3, PART 4)")
md_lines.append("")

for t_str in ['1', '2', '3', '4', '5']:
    md_lines.append(f"# 📘 PRACTICE TEST {t_str}")
    md_lines.append("")
    
    # Quick Answer Key Grid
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
    
    # Part 3 & 4 first because they are printed on the test booklet!
    md_lines.append(f"### 👀 1. Part 3 & Part 4 – Đề {t_str} (Câu 41–100 | CÓ IN CHỮ TRÊN ĐỀ THI)")
    md_lines.append("*Mẹo: Nhìn mặt chữ Câu hỏi bên trái ➔ Khoanh ngay mặt chữ Đáp án đúng bên phải!*")
    md_lines.append("")
    md_lines.append("| Câu | Câu hỏi in trên đề (Question) | Đáp án đúng in trên đề (Answer) | 🎙️ Từ khóa / Câu chốt trong băng |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(41, 101):
        it = get_item(t_str, q_int)
        q_disp = f"**{it['q_text']}**" + (f"<br>*(Dịch: {it['q_trans']})*" if it['q_trans'] else "")
        a_disp = f"**`{it['ca']}`** – **{it['ans_text']}**" + (f"<br>*(Dịch: {it['ans_trans']})*" if it['ans_trans'] else "")
        kw_disp = it['kw'] if it['kw'] else "Nghe theo mạch 1-2-3"
        md_lines.append(f"| **{q_int}** | {q_disp} | {a_disp} | {kw_disp} |")
    md_lines.append("")
    
    # Part 2
    md_lines.append(f"### 🎧 2. Part 2 – Đề {t_str} (Câu 11–40 | HỎI - ĐÁP NGẮN)")
    md_lines.append("*Mẹo: Bắt 2–3 từ đầu câu hỏi ➔ Chọn ngay đáp án đúng!*")
    md_lines.append("")
    md_lines.append("| Câu | Câu hỏi nghe được (Audio Question) | Đáp án đúng (Correct Response) | 🔑 Mẹo bắt âm |")
    md_lines.append("| :---: | :--- | :--- | :--- |")
    for q_int in range(11, 41):
        it = get_item(t_str, q_int)
        q_disp = f"**{it['q_text']}**" + (f"<br>*(Dịch: {it['q_trans']})*" if it['q_trans'] else "")
        a_disp = f"**`{it['ca']}`** – **{it['ans_text']}**" + (f"<br>*(Dịch: {it['ans_trans']})*" if it['ans_trans'] else "")
        kw_disp = it['kw'] if it['kw'] else ""
        md_lines.append(f"| **{q_int}** | {q_disp} | {a_disp} | {kw_disp} |")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

with open('BANG_NHO_NHANH_500_CAU.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md_lines))

print("Created BANG_NHO_NHANH_500_CAU.md successfully! Total lines:", len(md_lines))

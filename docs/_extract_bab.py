# -*- coding: utf-8 -*-
"""Ekstrak bab kunci PDF trenches playbook utk jawaban 'dasar pembangunan'."""
from pypdf import PdfReader

r = PdfReader(r"D:\bots\trenches-playbook-bot\docs\the_trenches_playbook.pdf")
txt = ""
for pg in r.pages:
    txt += (pg.extract_text() or "") + "\n"

out = []
for bab in ["4. Setup yang Lebih Masuk Akal", "7. Inilah", "13. Jangan Salah",
            "15. Risk Filter", "23. Playbook yang Lebih Lengkap"]:
    i = txt.find(bab)
    if i >= 0:
        out.append("### " + bab[:45])
        out.append(txt[i:i + 700].replace("\r", ""))
        out.append("----")
open(r"D:\bots\trenches-playbook-bot\docs\_pdf_bab_kunci.txt", "w",
     encoding="utf-8").write("\n".join(out))
print("OK, bytes:", sum(len(x) for x in out))

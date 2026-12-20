from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

out = Path(__file__).parent / 'deliverables' / 'GridConv-Roman-Urdu-Guide.docx'
doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(.55); sec.bottom_margin = Inches(.55)
sec.left_margin = Inches(.72); sec.right_margin = Inches(.72)
normal = doc.styles['Normal']; normal.font.name = 'Arial'; normal.font.size = Pt(10)
normal.font.color.rgb = RGBColor(45, 55, 68)
normal.paragraph_format.space_after = Pt(4)
for style_name, size, color in [('Title', 24, '11505F'), ('Heading 1', 17, '116973'), ('Heading 2', 12, '176D77')]:
    st = doc.styles[style_name]; st.font.name = 'Arial'; st.font.size = Pt(size); st.font.bold = True; st.font.color.rgb = RGBColor.from_string(color)

def title(t, sub=None):
    p=doc.add_paragraph(style='Title'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(t)
    if sub:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run(sub); r.bold=True; r.font.color.rgb=RGBColor(85,105,120)
def h(t): doc.add_heading(t, level=1)
def p(t): doc.add_paragraph(t)
def q(question, answer):
    para=doc.add_paragraph(); para.paragraph_format.space_after=Pt(5)
    r=para.add_run(question+' '); r.bold=True; r.font.color.rgb=RGBColor(17,105,115)
    para.add_run(answer)

# Page 1
title('GridConv: Asaan Roman Urdu Guide', 'Project ka matlab, kaam karne ka tareeqa, aur demo ka plan')
h('1. Hamara project kis bare mein hai?')
p('GridConv aik computer project hai. Is mein hum computer ko likhay huay numbers aur tasveeron ko pehchan-na sikhate hain. Misal ke taur par, haath se likha hua 3 ya 8 computer ko dikhaya jata hai. Computer pehle bohat si misaalon se seekhta hai, phir nayi tasveer dekh kar andaza lagata hai ke is mein konsa number hai.')
p('Is project ka asal maqsad yeh dikhana hai ke aik chhota AI model kaise seekhta hai, aur usi kaam ko aik graphics card par ya aik se zyada graphics cards par kaise chalaya ja sakta hai. Hamara asal project yahi hai; humne is ka bunyadi sawal nahi badla.')
h('2. AI model aur training ka asaan matlab')
p('AI model ko aik student ki tarah samjhein. Usay bohat si number wali tasveerein dikhai jati hain aur saath sahi jawab bataya jata hai. Model apni ghalti dekhta hai aur aglay dafa behtar jawab dene ki koshish karta hai. Is baar humne MNIST naam ka mashhoor practice data aur ConvNet naam ka tasveer samajhne wala model use kiya hai.')
p('Training ka matlab model ko misaalon se sikhana hai. Testing ka matlab yeh dekhna hai ke model ne aisi tasveeron par kitna theek jawab diya jo us ne training ke waqt nahi dekhi thin.')
h('3. DDP aur AMP kya karte hain?')
p('Aik graphics card kaam akela kar sakta hai. Agar kai graphics cards hon to DDP ka tareeqa data ko un mein baant deta hai. Har card apna hissa seekhta hai aur phir apni seekhi hui maloomat doosron ke saath milata hai. Is se bara kaam kuch halaat mein jaldi ho sakta hai, lekin har baar nahi.')
p('AMP kuch hisaab kam jagah lene wale number format mein karta hai, taa ke kaam tez ho sake. Lekin computer ke hisaab mein thora farq aa sakta hai, is liye jawab ki durusti bhi check karni chahiye. Is project mein DDP ka matlab DistributedDataParallel aur AMP ka matlab Automatic Mixed Precision hai.')
h('4. Screen par kya dikh raha hai?')
p('Parallax naam ki website project ko samjhane ke liye bani hai. Is mein diagrams aur project ki tafseel dikhai jati hai. Yeh website asal graphics cards se live maloomat nahi leti aur khud training start nahi karti. Is liye website ke charts ko real waqt ki training ka saboot nahi kehna chahiye.')

# Page 2
doc.add_page_break()
title('AI Algorithms — Asaan Tareeqay Se')
h('5. Course ke algorithms project se kaise jurtay hain?')
p('Sir ke course mein mukhtalif tareeqay parhaye gaye hain. Har algorithm har project ke liye nahi hota. BFS aur A* raasta dhoondhne ke liye achay hain, jaise naqshay mein aik jagah se doosri jagah jana. Hamara bunyadi project raasta nahi dhoondhta, is liye BFS ya A* ko zabardasti lagana theek nahi hota.')
p('Course ka AI hissa dikhane ke liye humne aik chhota alag program banaya hai. Yeh training ke liye do settings chunta hai: aik waqt mein kitni tasveerein dekhni hain (batch size), aur data tayyar karne wale kitne helper workers hon. Yeh chhota add-on hai; yeh asal MNIST training ko khud nahi chalata.')
h('6. Chhoti choice list')
p('Batch size ke chaar options hain: 16, 32, 64, ya 128. Workers ke chaar options hain: 0, 2, 4, ya 8. Har batch size ko har workers choice ke saath mila kar 16 mumkin joray bante hain. Program in joron ko mukhtalif tareeqon se dhoondhta hai.')
h('7. Teen tareeqay')
q('Hill Climbing:', 'Yeh aik qareebi choice se shuru hota hai. Phir paas wali settings dekhta hai aur jis ka score behtar ho us taraf chalta hai. Jab aas paas koi behtar choice na mile to ruk jata hai. Yeh saada aur samajhne mein asaan hai, magar kabhi chhoti si behtari par ruk sakta hai aur sab se behtareen jawab miss kar sakta hai.')
q('Genetic Algorithm:', 'Yeh kai settings ko aik group ki tarah rakhta hai. Behtar settings ko chunta hai, un ki kuch baatein mila kar nayi settings banata hai, aur kabhi nayi random setting bhi azmata hai. Yeh baray choice sets mein madadgar ho sakta hai, magar har baar sab se behtareen jawab ki guarantee nahi deta.')
q('Exhaustive Search:', 'Yeh aik aik kar ke tamam 16 joray check karta hai. Is chhoti list mein yeh sab se yaqini tareeqa hai: diye gaye score ke mutabiq sab se behtar jora zaroor milta hai. Lekin agar choices laakhon ho jayein to sab check karna bohat waqt le sakta hai.')
h('8. Score aur program chalana')
p('Filhal program ka score aik banaya hua, misaali number hai. Kam score ko behtar samjha jata hai, magar yeh graphics card par liya gaya asal waqt nahi. Is liye hum yeh dawa nahi karte ke optimizer ne training ko waqai tez kar diya.')
p('Project ke folder mein terminal khol kar yeh commands chalayein: `python ai_optimizer.py --algorithm hill`, `python ai_optimizer.py --algorithm ga`, ya `python ai_optimizer.py --algorithm exhaustive`. Teeno ko check karne ke liye `python -m unittest -v` chalayein. Tests pass hue hain aur teeno tareeqay theek candidate dete hain.')
h('9. Kitna waqt aur jagah lag sakti hai?')
p('Agar kul N choices hon to Exhaustive Search har choice check karta hai; is liye choices barhne par us ka kaam bhi seedha barhta hai. Hill Climbing har qadam par sirf paas ki choices dekhta hai, lekin kai qadmon tak chal sakta hai. Genetic Algorithm har daur mein apne group ki settings check karta hai. Asal graphics card par har check ka waqt bhi jorna hoga; is liye sirf algorithm ka naam dekh kar tez ya sust nahi keh sakte.')

# Page 3
doc.add_page_break()
title('Limitations, Behtari aur Viva Sawal')
h('10. Project ki kamiyan aur hudood')
p('Yeh taleemi demo hai, tayyar bazari product nahi. Sab se bari baat yeh hai ke optimizer ka score abhi asli GPU se napa hua nahi. Website par live cluster ki maloomat nahi. Project chhote MNIST data aur aik model par bana hai, is liye yeh nahi keh sakte ke har bari tasveer ya har computer par bhi itna hi acha chalega.')
p('DDP mein kai graphics cards aapas mein baat karte hain. Agar model chhota ho ya cards ke darmiyan rabta sust ho to baat cheet mein waqt zaya ho sakta hai; aik card wala tareeqa tez bhi nikal sakta hai. AMP bhi har model mein ek jaisa faida nahi deta. Is liye dono tareeqon ko asal data par naapna zaroori hai.')
h('11. Isay behtar ya bazaar ke qabil kaise banayein?')
p('Pehle har setting ko asal computer par kai martaba chala kar waqt, jawab ki durusti aur memory likhein. Computer, graphics card aur data ki tafseel bhi record karein taa ke doosra shakhs test dobara kar sake. Phir zyada models aur data par test karein. Aakhir mein website ko asli test natijon se jorein, user login aur hifazat lagayein, aur ghalti ya band ho jane par bachao ka tareeqa banayein. In kaamon ke baghair isay production system nahi kehna chahiye.')
h('12. Sir ke samne demo ka plan')
p('Pehle website khol kar batayein ke project ka maqsad kya hai. Phir DDP aur AMP ko asaan alfaaz mein samjhayein. Us ke baad terminal mein Hill Climbing, Genetic Algorithm aur Exhaustive Search chala kar un ke candidates dikhayein. Saaf alfaaz mein batayein ke optimizer ka score sirf misaali hai, asli GPU result nahi. Aakhir mein tests aur limitations samjha dein.')
h('13. Mumkin viva sawal aur chhotay jawab')
q('Sawal: Project ka asal maqsad kya hai?', 'Jawab: MNIST number tasveeron par ConvNet ko sikhana aur single GPU ke muqable mein DDP aur AMP ka tareeqa samjhana.')
q('Sawal: BFS ya A* kyun nahi lagaya?', 'Jawab: Woh naqshay mein raasta dhoondhne ke tareeqay hain. Hamara training project raasta nahi dhoondhta, is liye unhein zabardasti lagana durust nahi hota.')
q('Sawal: Hill Climbing kaise kaam karta hai?', 'Jawab: Yeh qareebi settings mein se behtar score wali setting chunta rehta hai aur behtari na mile to ruk jata hai.')
q('Sawal: Genetic Algorithm mein kya hota hai?', 'Jawab: Yeh achi settings chunta, un ki baatein mila kar nayi settings banata aur kabhi random setting bhi azmata hai.')
q('Sawal: Chhoti list ke liye Exhaustive Search kyun acha hai?', 'Jawab: Kyun ke sirf 16 choices hain. Sab check kar ke is score ke liye yaqini behtareen choice deta hai.')
q('Sawal: Kya aap ne training ko tez sabit kar diya?', 'Jawab: Nahi. Maujooda score misaali hai. Tezi sabit karne ke liye asal GPU par baar baar waqt naapna hoga.')
q('Sawal: DDP kab sust ho sakta hai?', 'Jawab: Jab model chhota ho ya graphics cards ke darmiyan rabta sust ho, kyun ke un ko apni maloomat aapas mein milani hoti hai.')
q('Sawal: Is project ki sab se bari kami kya hai?', 'Jawab: Website live GPU data nahi dikhati aur optimizer ka score bhi asal measurement nahi. Yeh sirf taleemi prototype hai.')
q('Sawal: Isay bazaar ke qabil banane ke liye pehla qadam?', 'Jawab: Asal machines par kai martaba test kar ke waqt, durusti aur memory ka record banana.')
p('Yaad rahe: submit karne se pehle apne naam, student ID, sir ka naam aur semester presentation aur report mein khud likhein.')

# Footer with page number
for section in doc.sections:
    footer=section.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=footer.add_run('GridConv | Asaan Roman Urdu Guide  •  '); run.font.size=Pt(8); run.font.color.rgb=RGBColor(120,130,140)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
doc.save(out)
print(out)

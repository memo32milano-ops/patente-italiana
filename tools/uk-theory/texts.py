"""Store texts of Theory Ready UK -> store/uk-theory/listing.json (Google Play) and appstore.json (App Store)."""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'store', 'uk-theory')
EN = """Get ready for both parts of the UK theory test for cars: 50 multiple-choice questions and 14 hazard perception clips.

HAZARD PERCEPTION IN 3D, NEW EVERY TIME
• 14 kinds of developing hazard: child and ball, zebra crossing, side roads, cyclists, motorway traffic and more
• Every clip is built live, so you cannot learn it by heart
• Scored from 5 to 1 like the test, with a replay that shows the scoring window
• Full mock test: 14 clips, 15 hazards, pass mark 44 of 75

MULTIPLE CHOICE
• Mock test with 50 questions in 57 minutes, pass mark 43
• Three questions about a silent video, as in the test
• 280 of our own practice questions on 14 topics, each with an explanation
• Flag, review and repeat your mistakes

LEARN FASTER
• 19 short lessons, read aloud if you like
• Stopping distances, signs, motorway rules, CPR and defibrillators
• 3D driving mode on the left side of the road, with a question at every sign
• Translation into 50 languages on your phone, so you understand every word before you take the test in English
• No ads and no account

FREE AND PREMIUM
Start free: one topic complete, one mock test and three hazard clips a day. Premium opens everything: monthly, yearly or pay once. Subscriptions renew automatically until you cancel them in the store.

IMPORTANT
Theory Ready UK is an independent app. It is not made, approved or endorsed by the DVSA, the DVLA or the UK Government. The questions and clips are our own and are not the official DVSA question bank or clips. Facts were checked against The Highway Code (public sector information licensed under the Open Government Licence v3.0) and GOV.UK: https://www.gov.uk/guidance/the-highway-code and https://www.gov.uk/theory-test"""
AR = """استعد لجزئين الامتحان النظري البريطاني للسيارات: 50 سؤال اختيار من متعدد و14 مشهد لإدراك المخاطر.

إدراك المخاطر 3D، جديد في كل مرة
• 14 نوع من المخاطر: طفل وكرة، ممر مشاة، شوارع جانبية، دراجات، طرق سريعة وغيرها
• كل مشهد يُبنى مباشرة، فلا يمكن حفظه
• الدرجات من 5 إلى 1 مثل الامتحان، مع إعادة توضح وقت احتساب النقاط
• امتحان كامل: 14 مشهد و15 خطر، والنجاح من 44 من 75

الأسئلة
• امتحان تجريبي من 50 سؤال في 57 دقيقة، والنجاح من 43
• ثلاثة أسئلة عن فيديو صامت مثل الامتحان
• 280 سؤال تدريب من إعدادنا في 14 موضوع، وكل سؤال مع شرح
• تعليم الأسئلة ومراجعة الأخطاء

تعلّم أسرع
• 19 درس قصير يمكن سماعها
• وضع قيادة 3D على يسار الطريق مع سؤال عند كل علامة
• ترجمة على هاتفك لتفهم كل كلمة قبل الامتحان بالإنجليزية
• بدون إعلانات وبدون حساب

مجاني وPremium
ابدأ مجاناً: موضوع كامل وامتحان واحد وثلاثة مشاهد يومياً. Premium يفتح كل شيء: شهري أو سنوي أو دفعة واحدة. الاشتراكات تتجدد تلقائياً حتى تلغيها من المتجر.

مهم
Theory Ready UK تطبيق مستقل، وليس من إعداد DVSA أو DVLA أو الحكومة البريطانية ولا معتمداً منها. الأسئلة والمشاهد من إعدادنا وليست بنك الأسئلة أو المقاطع الرسمية. المصادر: https://www.gov.uk/guidance/the-highway-code و https://www.gov.uk/theory-test"""
PL = """Przygotuj się do obu części brytyjskiego egzaminu teoretycznego na samochód: 50 pytań i 14 klipów hazard perception.

HAZARD PERCEPTION W 3D, ZA KAŻDYM RAZEM NOWE
• 14 rodzajów zagrożeń: dziecko z piłką, przejście dla pieszych, drogi boczne, rowerzyści, autostrada i inne
• Każdy klip powstaje na żywo, więc nie da się go nauczyć na pamięć
• Punkty od 5 do 1 jak na egzaminie i powtórka z zaznaczonym czasem punktowania
• Pełny egzamin próbny: 14 klipów, 15 zagrożeń, próg 44 z 75

PYTANIA
• Egzamin próbny: 50 pytań w 57 minut, próg 43
• Trzy pytania do niemego filmu, jak na egzaminie
• 280 własnych pytań w 14 tematach, każde z wyjaśnieniem

UCZ SIĘ SZYBCIEJ
• 19 krótkich lekcji z lektorem
• Tryb jazdy 3D po lewej stronie drogi
• Tłumaczenie na telefonie: najpierw rozumiesz, potem zdajesz po angielsku
• Bez reklam i bez konta

PREMIUM
Zacznij za darmo. Premium otwiera wszystko: miesięcznie, rocznie lub jednorazowo. Subskrypcje odnawiają się automatycznie, dopóki ich nie anulujesz w sklepie.

WAŻNE
Theory Ready UK to niezależna aplikacja. Nie została stworzona ani zatwierdzona przez DVSA, DVLA ani rząd brytyjski. Pytania i klipy są nasze i nie są oficjalną bazą DVSA. Źródła: https://www.gov.uk/guidance/the-highway-code i https://www.gov.uk/theory-test"""
RO = """Pregătește-te pentru ambele părți ale testului teoretic auto din Marea Britanie: 50 de întrebări și 14 clipuri hazard perception.

HAZARD PERCEPTION 3D, MEREU NOU
• 14 tipuri de pericole: copil cu minge, trecere de pietoni, drumuri laterale, bicicliști, autostradă și altele
• Fiecare clip este creat pe loc, deci nu îl poți învăța pe de rost
• Punctaj de la 5 la 1, ca la test, și reluare cu fereastra de punctaj
• Test complet: 14 clipuri, 15 pericole, prag 44 din 75

ÎNTREBĂRI
• Test de probă: 50 de întrebări în 57 de minute, prag 43
• Trei întrebări despre un video fără sunet, ca la test
• 280 de întrebări proprii pe 14 teme, fiecare cu explicație

ÎNVAȚĂ MAI REPEDE
• 19 lecții scurte, citite cu voce tare
• Mod de condus 3D pe partea stângă
• Traducere pe telefon: înțelegi fiecare cuvânt înainte de testul în engleză
• Fără reclame și fără cont

PREMIUM
Începe gratuit. Premium deschide tot: lunar, anual sau plată unică. Abonamentele se reînnoiesc automat până le anulezi din magazin.

IMPORTANT
Theory Ready UK este o aplicație independentă. Nu este creată sau aprobată de DVSA, DVLA sau guvernul britanic. Întrebările și clipurile sunt ale noastre, nu banca oficială DVSA. Surse: https://www.gov.uk/guidance/the-highway-code și https://www.gov.uk/theory-test"""
T = {  # title (30), short (80), App Store subtitle (30), keywords (100), promo (170), text
 'en': ("Theory Test UK: Theory Ready", "Mock tests and new 3D hazard perception clips every time. Own questions, no ads.", "Questions + 3D hazard clips", "driving,licence,car,learner,highway,code,road,signs,mock,exam,provisional,2027,kit,pass,practice", "New 3D hazard clips every time you play, and mock tests with 50 questions in 57 minutes.", EN),
 'ar': ("Theory Test UK بالعربي", "الامتحان النظري البريطاني: أسئلة واختبار مخاطر 3D جديد كل مرة، مع ترجمة", "أسئلة ومخاطر 3D", "رخصة,بريطانيا,قيادة,سواقة,نظري,امتحان,علامات,مرور,انجلترا,theory,test,uk", "مشاهد مخاطر 3D جديدة في كل مرة وامتحانات من 50 سؤال في 57 دقيقة.", AR),
 'pl': ("Theory Test UK po polsku", "Brytyjska teoria: testy i nowe klipy hazard perception 3D, z tłumaczeniem", "Pytania i klipy 3D", "prawo,jazdy,anglia,uk,egzamin,teoria,znaki,testy,hazard,perception,kurs,highway,code", "Nowe klipy hazard perception 3D i testy: 50 pytań w 57 minut.", PL),
 'ro': ("Theory Test UK în română", "Testul teoretic britanic: întrebări și clipuri de pericole 3D, cu traducere", "Întrebări și clipuri 3D", "permis,auto,anglia,uk,examen,teorie,semne,chestionare,hazard,perception,highway,code", "Clipuri hazard perception 3D noi de fiecare dată și teste cu 50 de întrebări.", RO)}
for k, v in T.items(): assert len(v[0]) <= 30 and len(v[1]) <= 80 and len(v[2]) <= 30 and len(v[3]) <= 100 and len(v[4]) <= 170 and len(v[5]) <= 4000, (k, [len(x) for x in v])
P = {'en-GB': 'en', 'en-US': 'en', 'ar': 'ar', 'pl-PL': 'pl', 'ro': 'ro'}; A = {'en-GB': 'en', 'en-US': 'en', 'ar-SA': 'ar', 'pl': 'pl', 'ro': 'ro'}
json.dump(dict(title={k: T[v][0] for k, v in P.items()}, short={k: T[v][1] for k, v in P.items()}, full={k: T[v][5] for k, v in P.items()}), open(OUT + '/listing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({k: dict(name=T[v][0], subtitle=T[v][2], keywords=T[v][3], promo=T[v][4], description=T[v][5].replace(' on your phone', '')) for k, v in A.items()}, open(OUT + '/appstore.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')

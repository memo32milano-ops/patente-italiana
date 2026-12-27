"""Interface texts of the British edition: key -> (en, ar). Other languages translate the English text on the phone.
   python3 tools/uk-theory/ui_uk.py Assets/PatenteArabo/Resources/PatenteArabo/i18n"""
import json, glob, os, sys
UI = {
"home_sub":("Theory test for cars: questions, hazard perception in 3D and driving, in your language","الامتحان النظري البريطاني: أسئلة واختبار المخاطر 3D وقيادة، بلغتك"),
"study_sub":("Lessons and questions on all 14 topics","دروس وأسئلة على الـ14 موضوع كلها"),
"exam":("Theory test simulator","محاكي الامتحان النظري"),"exam_sub":("50 questions in 57 minutes, 43 to pass, with video questions","50 سؤال في 57 دقيقة، والنجاح من 43، ومعاهم أسئلة الفيديو"),
"drive_sub":("Drive on the left and answer at every sign and light","سوق على الشمال وجاوب عند كل علامة وكل إشارة"),
"review_due":("{0} questions to review today","{0} سؤال محتاجين مراجعة النهارده"),
"listen_sub":("Every question and answer read aloud in English","كل سؤال وإجاباته بيتقروا بصوت عالي بالإنجليزي"),
"disclaimer_short":("Independent app, not made or approved by the DVSA. Our own practice questions and clips. Tap for sources.","تطبيق مستقل، مش تابع للـDVSA ولا معتمد منها. أسئلة ومشاهد من إعدادنا. دوس عشان تشوف المصادر."),
"chapter_info":("{0} questions · {1}% seen","{0} سؤال · شفت {1}%"),
"best_errors":("Fewest mistakes","أقل عدد غلطات"),
"italian_only":("English only (translation hidden until I tap)","إنجليزي بس (الترجمة مستخبية لحد ما أدوس)"),
"speech_rate":("English voice speed","سرعة الصوت الإنجليزي"),
"disclaimer_long":("This app is independent. It is not made, approved or endorsed by the DVSA, the DVLA or the UK Government. The questions, pictures, explanations and 3D clips were made for this app from The Highway Code and GOV.UK guidance. They are not the official question bank or the official clips, and they may contain mistakes. When in doubt, The Highway Code and the law apply.","التطبيق ده مستقل، ومش من عمل الـDVSA أو الـDVLA أو الحكومة البريطانية ولا معتمد منهم. الأسئلة والصور والشرح ومشاهد 3D اتعملت للتطبيق ده من كتاب الطريق السريع (Highway Code) وإرشادات GOV.UK. مش بنك الأسئلة الرسمي ولا المقاطع الرسمية، وممكن يكون فيها غلط. لو شكّيت، المعتمد هو Highway Code والقانون."),
"listen_it":("Listen (English)","اسمع (إنجليزي)"),
"generic_true":("Read the question again and remember the right answer.","اقرا السؤال تاني وافتكر الإجابة الصح."),
"machine_note":("Machine translation by your phone. The English text is the one that counts.","ترجمة أوتوماتيك من موبايلك. النص الإنجليزي هو المعتمد."),
"exam_rules_title":("The theory test for cars","الامتحان النظري للعربيات"),
"rule_30":("50 questions in 57 minutes, 43 right answers to pass","50 سؤال في 57 دقيقة، والنجاح من 43 إجابة صح"),
"rule_20":("Four answers for each question, only one is right","كل سؤال له 4 إجابات، واحدة بس صح"),
"rule_3":("The last three questions are about a short silent video","آخر 3 أسئلة عن فيديو قصير من غير صوت"),
"rule_lang":("The real test is in English (Welsh is possible in Wales). Study with translation, then practise in English","الامتحان الحقيقي بالإنجليزي (وممكن بالويلزي في ويلز). ذاكر بالترجمة وبعدها اتدرب بالإنجليزي"),
"rule_audio":("Listening mode: every question is read aloud. At the real test you can ask for a voice-over when you book.","وضع الاستماع: كل سؤال بيتقرا بصوت عالي. في الامتحان الحقيقي تقدر تطلب القراءة الصوتية وانت بتحجز."),
"mode_real":("English only","إنجليزي بس"),
"instr1":("Flag a question to come back to it later. You can change your answers until you finish.","علّم على السؤال عشان ترجع له. تقدر تغيّر إجاباتك لحد ما تخلّص."),
"instr2":("Each question has four answers and only one is right.","كل سؤال له 4 إجابات وواحدة بس صح."),
"instr3":("The review page shows which questions are flagged or not answered.","صفحة المراجعة بتوريك الأسئلة المعلّمة واللي لسه ماتجاوبتش."),
"summary_help":("Check flagged and unanswered questions before you finish.","راجع الأسئلة المعلّمة والفاضية قبل ما تخلّص."),
"errors_time":("Pass mark: {0} · Time: {1}","درجة النجاح: {0} · الوقت: {1}"),
"you_answered":("You answered: {0} · Right answer: {1}","إجابتك: {0} · الإجابة الصح: {1}"),
"drive_intro":("The car drives by itself on the left: in town, on country roads and on the motorway. At signs, lights and crossings it stops and asks a matching question.","العربية بتسوق لوحدها على الشمال في المدينة والطرق الزراعية والسريع. عند العلامات والإشارات والممرات بتقف وتسألك سؤال مناسب."),
"one_answer":("One answer is right","إجابة واحدة صح"),"n_answers":("One answer is right","إجابة واحدة صح"),
"ch0":("Your way to the test","طريقك للامتحان"),"ch0_sub":("How the test works, booking, test day and scoring","نظام الامتحان والحجز ويوم الامتحان والدرجات"),
"ch1":("Alertness","الانتباه"),"ch2":("Attitude","السلوك على الطريق"),"ch3":("Safety and your vehicle","الأمان وعربيتك"),"ch4":("Safety margins","مسافات الأمان"),"ch5":("Hazard awareness","إدراك المخاطر"),
"ch6":("Vulnerable road users","مستخدمي الطريق الأكثر عرضة للخطر"),"ch7":("Other types of vehicle","أنواع العربيات التانية"),"ch8":("Vehicle handling","التحكم في العربية"),"ch9":("Motorway driving","القيادة على السريع"),"ch10":("Rules of the road","قواعد الطريق"),
"ch11":("Road and traffic signs","علامات وإشارات المرور"),"ch12":("Essential documents","الأوراق المطلوبة"),"ch13":("Incidents and emergencies","الحوادث والطوارئ"),"ch14":("Vehicle loading","تحميل العربية"),"ch15":("Video questions","أسئلة الفيديو"),
"auto_read":("Read every question aloud in English","اقرا كل سؤال بصوت عالي بالإنجليزي"),
"install_voice":("Install or change the English voice","نزّل أو غيّر الصوت الإنجليزي"),"install_voice_sub_ios":("How to download the English voice on iPhone","إزاي تنزّل الصوت الإنجليزي على الآيفون"),
"test_voice":("Test the English voice","جرّب الصوت الإنجليزي"),
"in_german":("Show in English","اعرضه بالإنجليزي"),
"pf_chapters":("All questions and lessons of the 14 topics","كل أسئلة ودروس الـ14 موضوع"),"pf_hazard":("Unlimited 3D hazard clips and full 14-clip mock tests","مشاهد مخاطر 3D بلا حدود وامتحانات كاملة من 14 مشهد"),
"pf_future":("Updates when the rules or the test change","تحديثات لما القوانين أو الامتحان يتغيروا"),
"premium_headline":("Everything for both parts of the test","كل اللي محتاجه لجزئين الامتحان"),
"premium_note":("Payment is handled by the store. The monthly and yearly plans renew automatically until you cancel them there. \"Pay once\" is not a subscription.","الدفع عن طريق المتجر. الشهري والسنوي بيتجددوا لوحدهم لحد ما تلغيهم من هناك. «ادفع مرة واحدة» مش اشتراك."),
"plan_yearly":("Yearly","سنوي"),"sub_yearly_plain":("Renews every year, cancel anytime.","بيتجدد كل سنة، وتقدر تلغي في أي وقت."),
"promo_title":("Unlock the whole theory test","افتح الامتحان النظري كله"),"promo_sub":("All topics, unlimited tests and 3D hazard clips","كل المواضيع وامتحانات ومشاهد مخاطر 3D بلا حدود"),
"promo_card_body":("You are {0}% ready. Premium opens every topic and lesson, unlimited tests, 3D hazard clips and driving.","جاهزيتك {0}%. Premium بيفتح كل المواضيع والدروس وامتحانات ومشاهد 3D وقيادة بلا حدود."),
"share_text":("I'm studying for the UK theory test with Theory Ready UK, questions and 3D hazard clips:","بذاكر للامتحان النظري البريطاني مع Theory Ready UK، أسئلة ومشاهد مخاطر 3D:"),
"share_invite":("Can you beat me? Study for the UK theory test in your language:","تقدر تغلبني؟ ذاكر النظري البريطاني بلغتك:"),
"search_hint":("Type at least 3 letters, in English or in your language","اكتب 3 حروف على الأقل، بالإنجليزي أو بلغتك"),
"app_sub":("Theory test and hazard perception","الامتحان النظري البريطاني"),
"ad_listen_d":("Every question read aloud in English","كل سؤال بيتقرا بالإنجليزي"),
"traps_sub":("Small words that change the answer: \"only\", \"must\", \"never\"","كلمات صغيرة بتغيّر الإجابة: «only» و«must» و«never»"),
"ed_1":("Your UK photocard driving licence. Without it you cannot take the test","رخصتك البريطانية الكارت. من غيرها مش هتمتحن"),
"ed_2":("Your booking confirmation: date, time and test centre","تأكيد الحجز: التاريخ والساعة والمركز"),
"ed_3":("Glasses or contact lenses if you need them","النضارة أو العدسات لو بتحتاجها"),
"ed_4":("Arrive at least 15 minutes early","وصّل قبل الميعاد بربع ساعة على الأقل"),
"ed_5":("Phone, watch, bags and notes go into a locker","الموبايل والساعة والشنط والورق بيتحطوا في خزنة"),
"ed_6":("Do one last full test the day before: questions and 14 clips","اعمل آخر امتحان كامل قبلها بيوم: الأسئلة و14 مشهد"),
"ed_rule_tries":("Failed: you must wait at least 3 working days before the next test","لو سقطت: لازم تستنى 3 أيام عمل على الأقل قبل الامتحان التاني"),
"ed_rule_foglio":("Passed: your certificate is valid for 2 years, and you must pass the practical test in that time","لو نجحت: الشهادة سارية سنتين ولازم تنجح في العملي خلالهم"),
"not_official":("Theory Ready UK is an independent app and is not affiliated with the DVSA, the DVLA or the UK Government. Always check GOV.UK.","Theory Ready UK تطبيق مستقل ومش تابع للـDVSA أو الـDVLA أو الحكومة البريطانية. راجع دايماً GOV.UK."),
"safety":("Key numbers and new rules","أهم الأرقام والقوانين الجديدة"),"safety_sub":("Limits, distances, penalties and changes","السرعات والمسافات والعقوبات والتعديلات"),
"safety_note":("Summary for study purposes, as of December 2026. Laws change: always check GOV.UK.","ملخص للمذاكرة لحد ديسمبر 2026. القوانين بتتغير، فراجع دايماً GOV.UK."),
"my_words_sub":("{0} English words saved","{0} كلمة إنجليزي محفوظة"),"my_words_empty":("Tap any English word in a question, then \"Save word\". It will appear here with its meaning and pronunciation.","دوس على أي كلمة إنجليزي في السؤال وبعدها «احفظ الكلمة». هتظهر هنا بمعناها ونطقها."),
"parle_sub":("Our app to learn English","تطبيقنا لتعلم الإنجليزي"),
"hand_in":("Finish","خلّص"),"hand_in_open":("{0} questions are not answered. Finish anyway?","{0} سؤال من غير إجابة. تخلّص برضه؟"),
"privacy_text":("No ads and no ad tracking. Your progress is stored only on this phone. Purchases go through Google Play. Languages without a ready translation are translated on the phone itself by Google's offline model. You can delete all your data at any time in Settings.","مفيش إعلانات ولا تتبّع. تقدمك محفوظ على الموبايل ده بس. الشراء عن طريق Google Play. اللغات اللي ملهاش ترجمة جاهزة بتتترجم على الموبايل نفسه بنموذج جوجل. تقدر تمسح كل بياناتك في أي وقت من الإعدادات."),
"splash_1":("You are in the right place to pass your theory test.","انت في المكان الصح عشان تنجح في النظري."),
"splash_2":("You are only a few steps away from your licence. Keep going!","فاضلك خطوات بسيطة على رخصتك. كمّل!"),
# hazard perception
"hazard":("Hazard perception","اختبار إدراك المخاطر"),"hazard_sub":("New 3D clips every time, scored like the real test","مشاهد 3D جديدة كل مرة، ودرجات زي الامتحان الحقيقي"),
"hz_how":("How it works","إزاي بيشتغل"),
"hz_1":("Watch the road as if you were driving. Tap the screen as soon as you see a hazard starting to develop.","اتفرج على الطريق كأنك سايق. دوس على الشاشة أول ما تشوف خطر بيبدأ يحصل."),
"hz_2":("A developing hazard makes you slow down, stop or change direction.","الخطر هو اللي يخليك تهدّي أو تقف أو تغيّر اتجاهك."),
"hz_3":("An early tap gives 5 points, then 4, 3, 2 and 1.","الدوسة البدري بـ5 نقط، وبعدها 4 و3 و2 و1."),
"hz_4":("Tapping all the time or in a rhythm scores 0.","لو فضلت تدوس على طول أو بإيقاع ثابت بتاخد 0."),
"hz_practice":("Endless practice","تدريب بلا نهاية"),"hz_practice_sub":("Every clip is built new, so you cannot learn it by heart. Your weakest hazards come first.","كل مشهد بيتعمل جديد، فمش هتحفظه. وأضعف نقطة عندك بتيجي الأول."),"hz_practice_go":("Start a clip","ابدأ مشهد"),
"hz_free":("Free today: {0} clips left","المجاني النهارده: فاضل {0} مشاهد"),"hz_limit":("The free plan includes {0} hazard clips per day.","الخطة المجانية فيها {0} مشاهد مخاطر في اليوم."),
"hz_mock":("Full mock test","امتحان كامل"),"hz_mock_sub":("14 clips with 15 hazards. Pass mark: 44 of 75.","14 مشهد فيهم 15 خطر. النجاح من 44 من 75."),"hz_mock_go":("Start the 14 clips","ابدأ الـ14 مشهد"),"hz_mock_premium":("The full 14-clip mock test is part of Premium.","الامتحان الكامل من 14 مشهد ضمن Premium."),
"hz_best":("Best result: {0} / {1}","أحسن نتيجة: {0} / {1}"),"hz_kinds":("Train one kind of hazard","اتدرب على نوع خطر معين"),
"hz_note":("All clips are our own 3D scenes. The real test uses other clips.","كل المشاهد من تصميمنا 3D. الامتحان الحقيقي فيه مقاطع تانية."),
"hz_clip":("Clip {0} of {1}","مشهد {0} من {1}"),"hz_points":("{0} of {1} points","{0} من {1} نقط"),
"hz_r5":("Perfect timing!","توقيت ممتاز!"),"hz_r3":("You saw it. Try to tap a little earlier.","شفته. حاول تدوس بدري شوية."),"hz_early":("You tapped before the hazard started. Tap again when it really develops.","دوست قبل ما الخطر يبدأ. دوس تاني لما يبدأ يحصل فعلاً."),
"hz_late":("Too late: the hazard had already developed.","متأخر: الخطر كان حصل خلاص."),"hz_none":("You missed this hazard. Watch it again.","الخطر ده فاتك. اتفرج عليه تاني."),"hz_cheat":("Too many taps or a steady rhythm: the real test would give 0 for this clip.","دوسات كتير أو بإيقاع ثابت: الامتحان الحقيقي هيديك 0 في المشهد ده."),
"hz_again":("Watch again","اتفرج تاني"),"hz_next":("Next clip","المشهد اللي بعده"),
"hz_ball":("Child and ball","طفل وكورة"),"hzx_ball":("The ball was the first clue.","الكورة كانت أول علامة."),
"hz_zebra":("Zebra crossing","ممر مشاة"),"hzx_zebra":("Someone walked towards the crossing and turned to cross.","حد كان ماشي ناحية الممر ولف عشان يعدي."),
"hz_pullout":("Parked car pulls out","عربية راكنة بتطلع"),"hzx_pullout":("The indicator came first, then the car moved.","الإشارة نوّرت الأول وبعدها العربية اتحركت."),
"hz_sideroad":("Car from a side road","عربية من شارع جانبي"),"hzx_sideroad":("The waiting car started to roll.","العربية المستنية بدأت تتحرك."),
"hz_turnacross":("Oncoming car turns across you","عربية جاية بتلف قدامك"),"hzx_turnacross":("It was indicating before it turned.","كانت مدية إشارة قبل ما تلف."),
"hz_bus":("Person in front of a bus","حد بيعدي قدام الأتوبيس"),"hzx_bus":("Expect people to step out from behind or in front of a bus.","توقع إن ناس تطلع من ورا أو قدام الأتوبيس."),
"hz_door":("Car door opens","باب عربية بيتفتح"),"hzx_door":("Leave a door's width when you pass parked cars.","سيب مسافة باب وانت معدي جنب العربيات الراكنة."),
"hz_cyclist":("Cyclist moves out","راكب عجلة بيخرج لبره"),"hzx_cyclist":("The parked van ahead forced the cyclist to move out.","الفان الراكن قدامه خلاه يخرج لبره."),
"hz_reverse":("Van reverses out","فان بيرجع لورا"),"hzx_reverse":("White lights mean it is about to reverse.","النور الأبيض معناه إنه هيرجع لورا."),
"hz_overtake":("Oncoming overtaking","عربية جاية بتعدي"),"hzx_overtake":("The oncoming car moved to your side of the road.","العربية اللي جاية دخلت في ناحيتك."),
"hz_sheep":("Animals on the road","حيوانات على الطريق"),"hzx_sheep":("One animal on the road usually means more to come.","لو شفت حيوان، غالباً في غيره جاي وراه."),
"hz_obstruct":("Oncoming van round an obstruction","فان جاي بيتفادى عائق"),"hzx_obstruct":("The blocked lane was on their side, but the van came through.","العائق كان في ناحيته، بس الفان دخل عليك."),
"hz_merge":("Car changes into your lane","عربية بتدخل حارتك"),"hzx_merge":("The indicator told you early that it wanted your lane.","الإشارة قالت لك بدري إنه عايز حارتك."),
"hz_brake":("Traffic ahead brakes","العربيات قدامك بتفرمل"),"hzx_brake":("Brake lights in both lanes: the traffic is slowing down.","أنوار فرامل في الحارتين: الطريق بيهدّي."),
"part2_go":("Part two: hazard perception","الجزء التاني: إدراك المخاطر"),"part1_score":("Part one: {0} / 50 (pass mark 43)","الجزء الأول: {0} / 50 (النجاح من 43)"),"part2_score":("Hazard perception: {0} / 75 (pass mark 44)","إدراك المخاطر: {0} / 75 (النجاح من 44)"),
"video_watch":("Watch the video","اتفرج على الفيديو"),"video_close":("Back to the question","ارجع للسؤال"),
}
SAFE = {'en': [
 ("Speed limits for cars", ["Built-up areas: 30 mph, in Wales 20 mph, unless signs show another limit.", "Single carriageway 60 mph, dual carriageway and motorway 70 mph.", "With a trailer or caravan: 50 mph on single, 60 mph on dual carriageways and motorways."]),
 ("Stopping distances", ["20 mph: 12 m. 30 mph: 23 m. 40 mph: 36 m.", "50 mph: 53 m. 60 mph: 73 m. 70 mph: 96 m.", "Two-second gap when dry, four seconds when wet, up to ten times more on ice."]),
 ("Alcohol, phone, belt", ["England, Wales and Northern Ireland: 35 micrograms per 100 ml of breath. Scotland: 22.", "The government has consulted on a lower limit for England and Wales. No date had been set in December 2026.", "Phone in the hand: £200 and six points.", "No seat belt: up to £500."]),
 ("New drivers", ["Six points in the first two years: licence lost, both tests again.", "The theory certificate is valid for two years."]),
 ("Rules many people forget", ["Give way to people crossing or waiting to cross at a junction.", "At least 1.5 m when you pass a cyclist at up to 30 mph; 10 mph and 2 m for horses.", "The theory test now asks more about CPR and defibrillators."])],
 'ar': [
 ("حدود السرعة", ["داخل المدن 30 ميل/س، وفي ويلز 20، إلا لو العلامات قالت غير كده.", "طريق مفرد 60 ميل/س، والمزدوج والسريع 70.", "مع مقطورة: 50 على المفرد و60 على المزدوج والسريع."]),
 ("مسافة الوقوف", ["20 ميل: 12 متر. 30: 23 متر. 40: 36 متر.", "50: 53 متر. 60: 73 متر. 70: 96 متر.", "ثانيتين في الجفاف، و4 ثواني في المطر، ولحد 10 أضعاف على التلج."]),
 ("الكحول والموبايل والحزام", ["إنجلترا وويلز وأيرلندا الشمالية: 35 ميكروجرام لكل 100 مل نفَس. اسكتلندا: 22.", "الحكومة عملت استشارة لتقليل الحد في إنجلترا وويلز، ومفيش ميعاد محدد لحد ديسمبر 2026.", "الموبايل في الإيد: 200 جنيه إسترليني و6 نقط.", "من غير حزام: لحد 500 جنيه."]),
 ("السواق الجديد", ["6 نقط في أول سنتين: الرخصة بتتسحب وتعيد الامتحانين.", "شهادة النظري سارية سنتين."]),
 ("قواعد ناس كتير بتنساها", ["ادي الأولوية للي بيعدي أو مستني يعدي عند التقاطع.", "متر ونص على الأقل من راكب العجلة لحد 30 ميل/س، و10 ميل ومترين للخيل.", "الامتحان بقى فيه أسئلة أكتر عن الإنعاش وجهاز الصدمات."])]}
SRC = [("GOV.UK: The Highway Code", "https://www.gov.uk/guidance/the-highway-code"), ("GOV.UK: Theory test for cars", "https://www.gov.uk/theory-test")]
if __name__ == '__main__':
    B = sys.argv[1]
    for p in glob.glob(os.path.join(B, 'ui_*.json')):
        code = os.path.basename(p)[3:-5]; d = json.load(open(p, encoding='utf-8'))
        for k in [k for k in d if k.startswith(('chc', 'chq', 'ch1', 'ch2')) and k not in UI]: d.pop(k)
        for k, v in UI.items():
            if code == 'en': d[k] = v[0]
            elif code == 'ar': d[k] = v[1]
            else: d.pop(k, None)
        if code == 'de':
            for k in list(d):
                if any(w in d[k] for w in ('Deutsch', 'Führerschein', 'Klasse B')): d.pop(k)
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    en = json.load(open(os.path.join(B, 'ui_en.json'), encoding='utf-8')); ar = json.load(open(os.path.join(B, 'ui_ar.json'), encoding='utf-8'))
    print('texts', len(en), 'missing ar', [k for k in en if k not in ar], 'left over', [k for k in en if any(w in en[k] for w in ('German', 'Führerschein', 'Klasse', 'two weeks', 'driving school'))])
    for f in glob.glob(os.path.join(B, 'safe_*.json*')): os.remove(f)
    for l, secs in SAFE.items(): json.dump(dict(sections=[dict(t=t, b=b) for t, b in secs], src=[dict(t=t, u=u) for t, u in SRC]), open(os.path.join(B, 'safe_%s.json' % l), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

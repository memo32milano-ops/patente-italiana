using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    public class ExamOptions
    {
        public bool Translation;   // show the user's language under each statement
        public bool Audio;         // read every statement aloud (like the headphones option at the real exam)
        public string Name = "NOM PRÉNOM";
        public ExamMode Mode = Course.DefaultMode;   // official numbers of the licence being studied
    }

    // ------------------------------------------------------------------ intro (app style, user's language)
    public class ExamIntroPage : Page
    {
        readonly bool _audio;
        public ExamIntroPage(bool audio = false) { _audio = audio; }

        public static bool DefaultHelp
        {
            get => PlayerPrefs.GetInt("pa_exam_help", 0) == 1;
            set { PlayerPrefs.SetInt("pa_exam_help", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>Opens the exam (or the paywall when the free plan limit is reached).</summary>
        public static void Open(bool audio)
        {
            if (audio && !(Course.IsPro ? Premium.HasPro : Premium.HasListen)) { App.I.Go(() => Course.IsPro ? (Page)new ProPaywallPage(Lang.T("listen_pro")) : new PaywallPage(Lang.T("listen_premium"), Premium.AddListen)); return; }
            if (!Premium.CanStartExam) { App.I.Go(() => Course.IsPro ? (Page)new ProPaywallPage(Lang.T("exam_limit_n", Premium.FreeProExamsPerDay)) : new PaywallPage(Lang.T("exam_limit_n", Premium.FreeExamsPerDay), Premium.AddExams)); return; }
            App.I.Go(() => new ExamIntroPage(audio));
        }

        public override void Build(VisualElement root)
        {
            Chrome.TopBar(root, _audio ? Lang.T("listen") : Lang.T("exam"));
            var sc = U.Scroll(root);
            var c = sc.contentContainer;
            c.style.paddingLeft = 80; c.style.paddingRight = 80; c.style.paddingBottom = 40;

            var rules = U.Col(c, "card");
            U.T(rules, Lang.T("exam_rules_title"), "h2");
            var opt = new ExamOptions { Audio = _audio, Translation = DefaultHelp && !Lang.IsBase, Name = PlayerPrefs.GetString("pa_name", "NOM PRÉNOM") };
            var modes = Course.Modes;
            int saved = Mathf.Clamp(PlayerPrefs.GetInt("pa_exmode_" + Course.Id, 0), 0, modes.Count - 1);
            opt.Mode = modes[saved];
            var ruleBox = U.Col(rules);
            void ShowRules()
            {
                ruleBox.Clear();
                var cm = opt.Mode;
                if (Course.IsB)
                {
                    U.T(ruleBox, "- " + Lang.T("rule_30"), "ex-text");
                    U.T(ruleBox, "- " + Lang.T("rule_20"), "ex-text");
                    U.T(ruleBox, "- " + Lang.T("rule_3"), "ex-text");
                }
                else
                {
                    U.T(ruleBox, "- " + Lang.T("rule_n", cm.Questions), "ex-text");
                    U.T(ruleBox, "- " + Lang.T("rule_min", cm.Minutes), "ex-text");
                    U.T(ruleBox, "- " + Lang.T("rule_err", cm.MaxErrors), "ex-text");
                    U.T(ruleBox, "- " + Lang.T(cm.Key + "_info"), "ex-text", "muted");
                }
                U.T(ruleBox, "- " + Lang.T("rule_lang"), "ex-text");
                if (_audio) U.T(ruleBox, "- " + Lang.T("rule_audio"), "ex-text", "gold");
            }
            ShowRules();

            if (modes.Count > 1)
            {
                var typeCard = U.Col(c, "card");
                U.T(typeCard, Lang.T("exam_type"), "h2");
                var trow = U.Row(typeCard, "wrap");
                var btns = new List<Button>();
                for (int i = 0; i < modes.Count; i++)
                {
                    int ii = i;
                    var m = modes[i];
                    Button b = null;
                    b = U.B(trow, Lang.T(m.Key) + "  (" + m.Questions + " / " + m.Minutes + "' / " + m.MaxErrors + ")", () =>
                    {
                        opt.Mode = modes[ii];
                        PlayerPrefs.SetInt("pa_exmode_" + Course.Id, ii);
                        foreach (var x in btns) x.RemoveFromClassList("btn-primary");
                        b.AddToClassList("btn-primary");
                        ShowRules();
                    }, i == saved ? "btn-primary" : "");
                    btns.Add(b);
                }
            }
            var modeCard = U.Col(c, "card");
            U.T(modeCard, Lang.T("exam_mode"), "h2");
            var row = U.Row(modeCard, "wrap");
            Button real = null, help = null;
            real = U.IB(row, "exam", Lang.T("mode_real"), () => { opt.Translation = false; real.AddToClassList("btn-primary"); help.RemoveFromClassList("btn-primary"); }, opt.Translation ? "" : "btn-primary");
            help = U.IB(row, "language", Lang.T("mode_help"), () => { opt.Translation = true; help.AddToClassList("btn-primary"); real.RemoveFromClassList("btn-primary"); }, opt.Translation ? "btn-primary" : "");
            if (Lang.IsBase) help.SetEnabled(false);

            var nameCard = U.Col(c, "card");
            U.T(nameCard, Lang.T("candidate_name"), "h2");
            var tf = new TextField { value = opt.Name, maxLength = 40 };
            tf.style.fontSize = 32;
            tf.style.height = 70;
            tf.RegisterValueChangedCallback(e => { opt.Name = e.newValue.ToUpperInvariant(); PlayerPrefs.SetString("pa_name", opt.Name); });
            nameCard.Add(tf);

            var go = U.IB(c, "play", Lang.T("start_exam"), () => { Premium.ExamStarted(); App.I.Go(() => new ExamPage(opt), false); }, "btn-green");
            go.style.height = 130;
            go.style.fontSize = 44;
        }
    }

    // ------------------------------------------------------------------ the replica of the French ETG exam tablet
    /// <summary>
    /// Like the code exam in an approved centre: 40 questions one after the other, 20 seconds each,
    /// the number of expected answers on the banner, answer keys A B C D, "Corriger" and "Valider".
    /// There is no going back to a question once it is validated (or its time is over).
    /// </summary>
    public class ExamPage : Page
    {
        enum View { Welcome, Questions }

        readonly ExamOptions _opt;
        readonly List<Stmt> _sheet;
        readonly int[] _ans;
        readonly string _session;
        readonly ExamMode _mode;
        View _view = View.Welcome;
        int _cur;
        float _qLeft;          // seconds left for the current question
        float _used;           // seconds spent in the whole exam
        bool _running, _finished, _waitVoice;
        VisualElement _scaler, _frame, _bar;
        Label _clock;
        double _lastReal = -1;

        const float W = 1440, H = 1080;
        float Per => Mathf.Max(5, _mode.PerQuestion);

        public ExamPage(ExamOptions opt)
        {
            _opt = opt;
            _mode = opt.Mode ?? Course.DefaultMode;
            // at the real exam the themes come mixed
            var rnd = new System.Random();
            _sheet = Listato.ExamSheet(_mode).OrderBy(_ => rnd.Next()).ToList();
            _ans = new int[_sheet.Count];
            _session = UnityEngine.Random.Range(100000, 999999).ToString();
            if (opt.Translation) QuestionText.PrefetchAll(_sheet, (d, n) => { if (d == n && _view == View.Questions && !_finished) Render(); }, () => _finished);
        }

        /// <summary>Store screenshots: open directly on a question with one answer chosen.</summary>
        public void ShotQuestions()
        {
            _view = View.Questions; _running = true; _cur = Mathf.Min(11, _sheet.Count - 1);
            for (int i = 0; i < _cur && i < _ans.Length; i++) _ans[i] = _sheet[i].k;
            _qLeft = Per * 0.6f;
            if (_cur < _sheet.Count) _ans[_cur] = 1;
        }

        public override bool OnBack()
        {
            if (_finished) return false;
            App.I.Dialog(Lang.T("exit_exam"), Lang.T("exit_exam_body"),
                (Lang.T("cancel"), null, ""),
                (Lang.T("exit"), () => { _finished = true; App.I.Back(); }, "btn-red"));
            return true;
        }

        public override void OnHide() { FrenchTts.Stop(); }
        public override bool Busy => _running && !_finished;

        public override void Build(VisualElement root)
        {
            var bg = U.El(root, "ex-root");
            bg.languageDirection = LanguageDirection.LTR;
            _scaler = U.El(bg);
            _scaler.style.width = W; _scaler.style.height = H;
            _scaler.style.flexShrink = 0;
            bg.RegisterCallback<GeometryChangedEvent>(_ => Fit(bg));
            Render();
        }

        void Fit(VisualElement bg)
        {
            float w = bg.layout.width, h = bg.layout.height;
            if (w <= 0 || h <= 0) return;
            float k = Mathf.Min(w / W, h / H);
            _scaler.style.scale = new Scale(new Vector3(k, k, 1));
            _scaler.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));
        }

        public override void Tick(float dt)
        {
            if (!_running || _finished || _view != View.Questions || _waitVoice) { _lastReal = -1; return; }
            // wall-clock time: like the real exam, the clock keeps running while the app is in the background
            double now = Time.realtimeSinceStartupAsDouble;
            if (_lastReal >= 0) { float d = (float)(now - _lastReal); _qLeft -= d; _used += d; }
            _lastReal = now;
            ShowClock();
            Gamify.StudyTick(dt);
            if (_qLeft <= 0) NextQuestion();
        }

        void ShowClock()
        {
            float left = Mathf.Max(0, _qLeft);
            if (_clock != null)
            {
                _clock.text = Mathf.CeilToInt(left).ToString();
                _clock.style.color = left <= 5 ? U.Hex("DC1E28") : U.Hex("FFFFFF");
            }
            if (_bar != null)
            {
                _bar.style.width = Length.Percent(100f * left / Per);
                _bar.style.backgroundColor = left <= 5 ? U.Hex("DC1E28") : U.Hex("F2B705");
            }
        }

        void Render()
        {
            _scaler.Clear();
            _clock = null; _bar = null;
            _frame = U.Col(_scaler, "etg-frame");
            if (_view == View.Welcome) Welcome(); else Question();
        }

        // ---------- welcome page (like the tablet before the session starts)
        void Welcome()
        {
            var head = U.RowLtr(_frame, "etg-head");
            var t = new Label("Épreuve théorique générale"); t.AddToClassList("etg-head-title"); head.Add(t);
            var r = new Label("Simulation non officielle"); r.AddToClassList("etg-head-right"); head.Add(r);

            var p = U.Col(_frame, "etg-welcome");
            Line(p, "Session d'entraînement n° " + _session, "etg-w-title");
            Line(p, "Candidat : " + _opt.Name, "etg-w-text");
            Line(p, "• " + _sheet.Count + " questions, une seule fois chacune.", "etg-w-text");
            Line(p, "• " + (int)Per + " secondes pour répondre à chaque question.", "etg-w-text");
            Line(p, "• Le nombre de réponses attendues est indiqué au-dessus des propositions.", "etg-w-text");
            Line(p, "• Touchez une ou plusieurs lettres, puis « Valider ». « Corriger » efface votre choix.", "etg-w-text");
            Line(p, "• Une question validée ne peut plus être modifiée.", "etg-w-text");
            Line(p, "• Pour réussir : au moins " + (_sheet.Count - _mode.MaxErrors) + " bonnes réponses sur " + _sheet.Count + ".", "etg-w-text");
            if (_opt.Translation)
            {
                U.T(p, Lang.T("instr1"), "etg-w-tr");
                U.T(p, Lang.T("instr2"), "etg-w-tr");
                U.T(p, Lang.T("instr3"), "etg-w-tr");
            }
            var b = U.Raw(p, "Commencer l'examen", () => { _view = View.Questions; _running = true; _cur = 0; StartQuestion(); }, "etg-start");
            b.style.marginTop = 40;
            if (_opt.Translation) U.T(p, Lang.T("ready_exam"), "etg-w-tr").style.unityTextAlign = TextAnchor.MiddleCenter;
        }

        static void Line(VisualElement p, string text, string cls) { var l = new Label(text); l.AddToClassList(cls); p.Add(l); }

        void StartQuestion()
        {
            _qLeft = Per;
            _lastReal = -1;
            Render();
            if (_opt.Audio)
            {
                // the 20 seconds start once the question has been read, like the audio option at the exam centre
                _waitVoice = true;
                FrenchTts.Speak(Mcq.Spoken(_sheet[_cur]), () => { _waitVoice = false; _lastReal = -1; });
            }
        }

        // ---------- question screen
        void Question()
        {
            var s = _sheet[_cur];

            var head = U.RowLtr(_frame, "etg-head");
            var qn = new Label("Question " + (_cur + 1) + " / " + _sheet.Count); qn.AddToClassList("etg-head-title"); head.Add(qn);
            var right = U.RowLtr(head);
            if (_opt.Audio)
            {
                var spk = U.Raw(right, "", () => FrenchTts.Speak(Mcq.Spoken(s)), "etg-spk");
                U.Icon(spk, "speaker", 36, U.Hex("FFFFFF"));
            }
            _clock = new Label(((int)Per).ToString()); _clock.AddToClassList("etg-clock"); right.Add(_clock);

            var track = U.El(_frame, "etg-track");
            _bar = U.El(track, "etg-bar");
            ShowClock();

            var body = U.RowLtr(_frame, "etg-body");
            var img = U.El(body, "etg-img");
            var fig = Listato.Figure(s);
            if (fig != null) img.style.backgroundImage = new StyleBackground(fig);
            else { var none = new Label("?"); none.AddToClassList("etg-noimg"); img.Add(none); }

            var col = U.Col(body, "etg-right");
            var q = new Label(s.it); q.AddToClassList("etg-q"); col.Add(q);
            string[] parts = _opt.Translation ? Mcq.Parts(s, out _) : null;
            if (parts != null && parts.Length > 0) U.T(col, parts[0], "etg-tr");

            var banner = new Label(s.NRight == 1 ? "1 réponse attendue" : s.NRight + " réponses attendues");
            banner.AddToClassList("etg-banner"); col.Add(banner);
            if (_opt.Translation) U.T(col, Lang.T(s.NRight == 1 ? "one_answer" : "n_answers", s.NRight), "etg-tr");

            for (int i = 0; i < s.o.Length; i++)
            {
                var row = U.RowLtr(col, "etg-opt");
                var l = new Label(Stmt.Letter(i)); l.AddToClassList("etg-opt-letter"); row.Add(l);
                var oc = U.Col(row); oc.style.flexShrink = 1; oc.style.flexGrow = 1;
                var ot = new Label(s.o[i]); ot.AddToClassList("etg-opt-text"); oc.Add(ot);
                var tr = Mcq.PartOption(parts, i);
                if (!string.IsNullOrEmpty(tr)) U.T(oc, tr, "etg-tr");
            }

            // answer keys
            var keys = U.RowLtr(_frame, "etg-keys");
            for (int i = 0; i < s.o.Length; i++)
            {
                int ii = i;
                bool on = (_ans[_cur] & (1 << i)) != 0;
                var k = U.Raw(keys, Stmt.Letter(i), () => { Sfx.Click(); _ans[_cur] ^= 1 << ii; Render(); }, "etg-key");
                if (on) k.AddToClassList("etg-key-on");
            }
            var spacer = U.El(keys); spacer.style.flexGrow = 1;
            var fix = U.Raw(keys, "Corriger", () => { _ans[_cur] = 0; Render(); }, "etg-fix");
            fix.SetEnabled(_ans[_cur] != 0);
            var ok = U.Raw(keys, "Valider", NextQuestion, "etg-ok");
            ok.SetEnabled(_ans[_cur] != 0);
            if (_opt.Translation)
            {
                var hint = U.T(_frame, Lang.T("summary_help"), "etg-tr");
                hint.style.marginLeft = 40; hint.style.marginRight = 40;
            }
        }

        void NextQuestion()
        {
            if (_finished) return;
            FrenchTts.Stop();
            _waitVoice = false;
            if (_cur < _sheet.Count - 1) { _cur++; StartQuestion(); }
            else Finish();
        }

        void Finish()
        {
            if (_finished) return;
            _finished = true;
            _running = false;
            FrenchTts.Stop();
            int errors = 0;
            for (int i = 0; i < _sheet.Count; i++)
            {
                bool ok = _sheet[i].Right(_ans[i]);
                if (!ok) errors++;
                Srs.Record(_sheet[i].id, ok, false);
            }
            Srs.ExamDone(errors, _mode.MaxErrors);
            Gamify.ExamFinished(errors <= _mode.MaxErrors ? Mathf.Min(errors, 3) : 99);
            ExamHistory.Add(_sheet, _ans, errors, _used, _mode.MaxErrors);
            Challenge.Submit(true);
            var sheet = _sheet; var ans = _ans; var mode = _mode; float used = _used;
            App.I.Go(() => new ExamResultPage(sheet, ans, false, used, mode.MaxErrors), false);
        }
    }

    // ------------------------------------------------------------------ result (app style, user's language)
    public class ExamResultPage : Page
    {
        readonly List<Stmt> _sheet;
        readonly int[] _ans;
        readonly bool _timeUp;
        readonly float _used;
        readonly int _maxErrors;

        public ExamResultPage(List<Stmt> sheet, int[] ans, bool timeUp, float used, int maxErrors = 5)
        { _sheet = sheet; _ans = ans; _timeUp = timeUp; _used = used; _maxErrors = maxErrors; }

        public override void Build(VisualElement root)
        {
            int errors = 0;
            for (int i = 0; i < _sheet.Count; i++) if (!_sheet[i].Right(_ans[i])) errors++;
            bool pass = errors <= _maxErrors;
            if (pass) Sfx.Right(); else Sfx.Wrong();

            Chrome.TopBar(root, Lang.T("result"), () => App.I.GoHome());
            var sc = U.Scroll(root);
            var c = sc.contentContainer;
            c.style.paddingLeft = 50; c.style.paddingRight = 50; c.style.paddingBottom = 40;

            var head = U.Col(c, "card", pass ? "verdict-ok" : "verdict-ko");
            head.style.alignItems = Align.Center;
            U.It(head, pass ? "FAVORABLE" : "DÉFAVORABLE", "title");
            U.It(head, (_sheet.Count - errors) + " / " + _sheet.Count, "title");
            U.T(head, pass ? Lang.T("passed") : Lang.T("failed"), "h2");
            int m = Mathf.FloorToInt(_used / 60), s = Mathf.FloorToInt(_used % 60);
            U.T(head, Lang.T("errors_time", errors, m + ":" + s.ToString("00")), "subtitle");

            var btns = U.Row(c);
            btns.style.justifyContent = Justify.Center;
            U.IB(btns, "review", Lang.T("new_exam"), () => { App.I.GoHome(); ExamIntroPage.Open(false); }, "btn-primary");
            U.IB(btns, "home", Lang.T("home"), () => App.I.GoHome());

            if (pass)
            {
                Fx.Confetti();
                if (!Premium.HasExams)
                {
                    var up = U.Row(c, "card", "card-hl");
                    up.style.alignItems = Align.Center;
                    U.Icon(up, "premium", 64, U.Hex("F2C94C"));
                    var ut = U.T(up, Lang.T("passed_upsell"), "bold", "wraptext");
                    ut.style.flexShrink = 1; ut.style.flexGrow = 1; ut.style.marginLeft = 18; ut.style.marginRight = 18;
                    U.B(up, Lang.T("go_premium"), () => App.I.Go(() => new PaywallPage(null, Premium.AddExams)), "btn-gold", "btn-small");
                }
            }
            if (errors > 0) U.T(c, Lang.T("your_errors"), "h2").style.marginTop = 20;
            for (int i = 0; i < _sheet.Count; i++)
            {
                var st = _sheet[i];
                if (st.Right(_ans[i])) continue;
                var card = U.Row(c, "card", "verdict-ko");
                card.style.alignItems = Align.FlexStart;
                var fig = Listato.Figure(st);
                if (fig != null) { var f = U.Img(card, fig, "figure"); f.style.width = 260; f.style.height = 200; f.style.flexShrink = 0; }
                var col = U.Col(card);
                col.style.flexGrow = 1; col.style.flexShrink = 1;
                U.It(col, (i + 1) + ". " + st.it, "it-text").style.fontSize = 32;
                var parts = Mcq.Parts(st, out _);
                if (parts != null && parts.Length > 0) U.T(col, parts[0], "tr-text").style.fontSize = 28;
                Mcq.Options(col, st, _ans[i], true, null, true, 28);
                U.T(col, Lang.T("you_answered", Mcq.Answer(_ans[i]), st.Letters), "bold", "red").style.marginTop = 8;
                QuestionText.ShowExplanation(col, st);
            }
        }
    }
}

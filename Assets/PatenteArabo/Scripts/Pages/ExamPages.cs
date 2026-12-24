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
        public string Name = "MUSTER, ALEX";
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
            var opt = new ExamOptions { Audio = _audio, Translation = DefaultHelp && !Lang.IsBase, Name = PlayerPrefs.GetString("pa_name", "MUSTER, ALEX") };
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

    // ------------------------------------------------------------------ the class B theory exam
    /// <summary>
    /// Works like the computer exam for class B: 30 questions worth 110 points, tick boxes or a number to type,
    /// free movement between the questions, marking, an overview and handing in. No time limit.
    /// Original layout, not a copy of the official exam screen.
    /// </summary>
    public class ExamPage : Page
    {
        enum View { Welcome, Questions, Overview }

        readonly ExamOptions _opt;
        readonly List<Stmt> _sheet;
        readonly int[] _ans;
        readonly string[] _num;     // numbers typed by the candidate
        readonly bool[] _mark;
        readonly ExamMode _mode;
        View _view = View.Welcome;
        int _cur;
        float _used;           // seconds spent in the whole exam
        bool _running, _finished;
        VisualElement _scaler, _frame;
        Label _clock;
        double _lastReal = -1;

        const float H = 1080;

        public ExamPage(ExamOptions opt)
        {
            _opt = opt;
            _mode = opt.Mode ?? Course.DefaultMode;
            var rnd = new System.Random();
            _sheet = Listato.ExamSheet(_mode).OrderBy(_ => rnd.Next()).ToList();
            _ans = new int[_sheet.Count];
            _num = new string[_sheet.Count];
            _mark = new bool[_sheet.Count];
            for (int i = 0; i < _num.Length; i++) _num[i] = "";
            if (opt.Translation) QuestionText.PrefetchAll(_sheet, (d, n) => { if (d == n && _view == View.Questions && !_finished) Render(); }, () => _finished);
        }

        /// <summary>Store screenshots: open directly on a question with one answer chosen.</summary>
        public void ShotQuestions(string what = "exam")
        {
            _view = View.Questions; _running = true;
            _cur = Mathf.Max(0, _sheet.FindIndex(s => !s.IsNumber && !string.IsNullOrEmpty(s.f)));
            for (int i = 0; i < _cur; i++) _ans[i] = _sheet[i].k;
            if (_cur < _sheet.Count) _ans[_cur] = 1;
            if (what == "number") { int n = _sheet.FindIndex(s => s.IsNumber); if (n >= 0) { _cur = n; _num[n] = "1"; } }
            if (what == "overview") { for (int i = 0; i < 21; i++) _ans[i] = _sheet[i].k; _mark[3] = _mark[12] = true; _view = View.Overview; }
        }

        public override bool OnBack()
        {
            if (_finished) return false;
            App.I.Dialog(Lang.T("exit_exam"), Lang.T("exit_exam_body"),
                (Lang.T("cancel"), null, ""),
                (Lang.T("exit"), () => { _finished = true; App.I.Back(); }, "btn-red"));
            return true;
        }

        public override void OnHide() { GermanTts.Stop(); }
        public override bool Busy => _running && !_finished;

        public override void Build(VisualElement root)
        {
            var bg = U.El(root, "ex-root");
            bg.languageDirection = LanguageDirection.LTR;
            _scaler = U.El(bg);
            _scaler.style.width = 1440; _scaler.style.height = H;
            _scaler.style.flexShrink = 0;
            bg.RegisterCallback<GeometryChangedEvent>(_ => Fit(bg));
            Render();
        }

        void Fit(VisualElement bg)
        {
            float w = bg.layout.width, h = bg.layout.height;
            if (w <= 0 || h <= 0) return;
            // the sheet uses the whole phone screen: as wide as the display allows, never narrower than 4:3
            float W = Mathf.Clamp(H * w / h, 1440, 2340);
            _scaler.style.width = W;
            float k = Mathf.Min(w / W, h / H);
            _scaler.style.scale = new Scale(new Vector3(k, k, 1));
            _scaler.style.transformOrigin = new TransformOrigin(Length.Percent(50), Length.Percent(50));
        }

        public override void Tick(float dt)
        {
            if (!_running || _finished) { _lastReal = -1; return; }
            double now = Time.realtimeSinceStartupAsDouble;
            if (_lastReal >= 0) _used += (float)(now - _lastReal);
            _lastReal = now;
            if (_clock != null) _clock.text = Clock();
            Gamify.StudyTick(dt);
        }

        string Clock() => Mathf.FloorToInt(_used / 60).ToString("00") + ":" + Mathf.FloorToInt(_used % 60).ToString("00");
        bool Answered(int i) => _sheet[i].IsNumber ? _num[i].Length > 0 : _ans[i] != 0;

        void Render()
        {
            _scaler.Clear();
            _clock = null;
            _frame = U.Col(_scaler, "fs-frame");
            if (_view == View.Welcome) Welcome(); else if (_view == View.Overview) Overview(); else Question();
        }

        Label Text(VisualElement p, string text, string cls) { var l = new Label(text); l.AddToClassList(cls); p.Add(l); return l; }
        /// <summary>German text, with the learner's language under it in help mode.</summary>
        void Both(VisualElement p, string de, string key, string cls)
        {
            Text(p, de, cls);
            if (_opt.Translation) U.T(p, Lang.T(key), "fs-tr");
        }

        VisualElement Head(string left)
        {
            var head = U.RowLtr(_frame, "fs-head");
            Text(head, left, "fs-head-title");
            var right = U.RowLtr(head);
            right.style.alignItems = Align.Center;
            return right;
        }

        // ---------- before the start
        void Welcome()
        {
            Text(Head("Theorieprüfung Klasse B"), "Übung, keine amtliche Prüfung", "fs-head-right");
            var p = U.Col(_frame, "fs-welcome");
            Text(p, "Hallo " + _opt.Name + "!", "fs-w-title");
            Both(p, "30 Fragen mit zusammen 110 Punkten. Bestanden mit höchstens 10 Fehlerpunkten, aber nicht mit zwei falschen 5-Punkte-Fragen.", "rule_3", "fs-w-text");
            Both(p, "Kreuze alle richtigen Antworten an. Eine Frage zählt nur, wenn alles stimmt.", "instr2", "fs-w-text");
            Both(p, "Du kannst frei zwischen den Fragen wechseln und sie markieren. Es gibt kein Zeitlimit.", "instr1", "fs-w-text");
            Both(p, "In der Übersicht siehst du offene und markierte Fragen. Dort gibst du die Prüfung ab.", "instr3", "fs-w-text");
            var b = U.Raw(p, "Prüfung starten", () => { _view = View.Questions; _running = true; Show(0); }, "fs-start");
            b.style.marginTop = 30;
        }

        void Show(int i)
        {
            GermanTts.Stop();
            _cur = Mathf.Clamp(i, 0, _sheet.Count - 1);
            _view = View.Questions;
            Render();
            if (_opt.Audio) GermanTts.Speak(Mcq.Spoken(_sheet[_cur]));
        }

        // ---------- one question
        void Question()
        {
            var s = _sheet[_cur];
            var right = Head("Frage " + (_cur + 1) + " von " + _sheet.Count);
            Text(right, s.p + " Punkte", "fs-points");
            if (_opt.Audio)
            {
                var spk = U.Raw(right, "", () => GermanTts.Speak(Mcq.Spoken(s)), "fs-spk");
                U.Icon(spk, "speaker", 36, U.Hex("FFFFFF"));
            }
            _clock = Text(right, Clock(), "fs-clock");

            // progress: one small segment per question
            var track = U.RowLtr(_frame, "fs-track");
            for (int i = 0; i < _sheet.Count; i++)
            {
                var seg = U.El(track, "fs-seg", i == _cur ? "fs-seg-cur" : _mark[i] ? "fs-seg-mark" : Answered(i) ? "fs-seg-done" : "");
                seg.pickingMode = PickingMode.Ignore;
            }

            var body = U.RowLtr(_frame, "fs-body");
            var img = U.El(body, "fs-img");
            var fig = Listato.Figure(s);
            if (fig != null) img.style.backgroundImage = new StyleBackground(fig);

            var scr = new ScrollView(ScrollViewMode.Vertical);
            scr.AddToClassList("fs-right");
            scr.verticalScrollerVisibility = ScrollerVisibility.Auto;
            scr.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            body.Add(scr);
            var col = scr.contentContainer;
            Text(col, s.it, "fs-q");
            string[] parts = _opt.Translation ? Mcq.Parts(s, out _) : null;
            if (parts != null && parts.Length > 0) U.T(col, parts[0], "fs-tr");

            if (s.IsNumber) NumberPad(col, s);
            else
                for (int i = 0; i < s.o.Length; i++)
                {
                    int ii = i;
                    bool on = (_ans[_cur] & (1 << i)) != 0;
                    var row = U.Raw(col, "", () => { Sfx.Click(); _ans[_cur] ^= 1 << ii; Render(); }, "fs-opt", on ? "fs-opt-on" : "");
                    row.languageDirection = LanguageDirection.LTR;
                    var box = Text(row, on ? "×" : "", "fs-box");
                    if (on) box.AddToClassList("fs-box-on");
                    var oc = U.Col(row); oc.style.flexShrink = 1; oc.style.flexGrow = 1;
                    Text(oc, s.o[i], "fs-opt-text");
                    var tr = Mcq.PartOption(parts, i);
                    if (!string.IsNullOrEmpty(tr)) U.T(oc, tr, "fs-tr");
                }

            var keys = U.RowLtr(_frame, "fs-keys");
            var back = U.Raw(keys, "Zurück", () => Show(_cur - 1), "fs-key"); back.SetEnabled(_cur > 0);
            U.Raw(keys, _mark[_cur] ? "Markiert" : "Markieren", () => { Sfx.Click(); _mark[_cur] = !_mark[_cur]; Render(); }, "fs-key", _mark[_cur] ? "fs-key-mark" : "");
            U.Raw(keys, "Übersicht", () => { GermanTts.Stop(); _view = View.Overview; Render(); }, "fs-key");
            U.Raw(keys, _cur < _sheet.Count - 1 ? "Weiter" : "Zur Abgabe", () =>
            {
                if (_cur < _sheet.Count - 1) Show(_cur + 1);
                else { GermanTts.Stop(); _view = View.Overview; Render(); }
            }, "fs-key", "fs-key-next");
        }

        /// <summary>Number questions: the sentence with a gap, and a key pad.</summary>
        void NumberPad(VisualElement col, Stmt s)
        {
            string right = "";
            for (int i = 0; i < s.o.Length; i++) if (s.IsRight(i)) right = s.o[i];
            int at = right.IndexOf(s.z, StringComparison.Ordinal);
            string pre = at > 0 ? right.Substring(0, at).Trim() : "", post = at >= 0 ? right.Substring(at + s.z.Length).Trim() : "";
            var line = U.RowLtr(col, "fs-numline");
            if (pre != "") Text(line, pre, "fs-numtext");
            Text(line, _num[_cur] == "" ? " " : _num[_cur], "fs-numbox");
            if (post != "") Text(line, post, "fs-numtext");
            var pad = U.RowLtr(col, "fs-pad");
            foreach (var k in new[] { "1", "2", "3", "4", "5", "6", "7", "8", "9", ",", "0", "C" })
            {
                var kk = k;
                U.Raw(pad, k, () =>
                {
                    Sfx.Click();
                    var t = _num[_cur];
                    if (kk == "C") t = "";
                    else if (kk == ",") { if (t.Length > 0 && !t.Contains(",")) t += ","; }
                    else if (t.Length < 5) t += kk;
                    _num[_cur] = t;
                    _ans[_cur] = NumberMask(s, t);
                    Render();
                }, "fs-padkey");
            }
        }

        /// <summary>The typed number as an answer mask: right options, or bit 4 (no option) for a wrong number.</summary>
        static int NumberMask(Stmt s, string typed)
        {
            if (string.IsNullOrEmpty(typed)) return 0;
            return Same(typed, s.z) ? s.k : 8;
        }
        static bool Same(string a, string b)
        {
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            return float.TryParse(a.TrimEnd(',').Replace(',', '.'), System.Globalization.NumberStyles.Float, inv, out var x)
                && float.TryParse(b.Replace(',', '.'), System.Globalization.NumberStyles.Float, inv, out var y) && Mathf.Abs(x - y) < 0.001f;
        }

        // ---------- overview and handing in
        void Overview()
        {
            var right = Head("Übersicht");
            _clock = Text(right, Clock(), "fs-clock");
            var p = U.Col(_frame, "fs-over");
            if (_opt.Translation) U.T(p, Lang.T("summary_help"), "fs-tr");
            var grid = U.RowLtr(p, "fs-grid");
            for (int i = 0; i < _sheet.Count; i++)
            {
                int ii = i;
                U.Raw(grid, (i + 1).ToString(), () => Show(ii), "fs-cell", _mark[i] ? "fs-cell-mark" : Answered(i) ? "fs-cell-done" : "");
            }
            var leg = U.RowLtr(p, "fs-legend");
            Legend(leg, "fs-cell-done", "beantwortet"); Legend(leg, "fs-cell-mark", "markiert"); Legend(leg, "", "offen");
            var keys = U.RowLtr(_frame, "fs-keys");
            U.Raw(keys, "Zurück zu den Fragen", () => Show(_cur), "fs-key", "fs-key-wide");
            U.Raw(keys, "Prüfung abgeben", HandIn, "fs-key", "fs-key-next", "fs-key-wide");
        }

        void Legend(VisualElement p, string cls, string text)
        {
            var d = U.El(p, "fs-dot"); if (cls != "") d.AddToClassList(cls);
            Text(p, text, "fs-legtext");
        }

        void HandIn()
        {
            int open = 0;
            for (int i = 0; i < _sheet.Count; i++) if (!Answered(i)) open++;
            if (open == 0) { Finish(); return; }
            App.I.Dialog(Lang.T("hand_in"), Lang.T("hand_in_open", open), (Lang.T("cancel"), null, ""), (Lang.T("hand_in"), Finish, "btn-primary"));
        }

        void Finish()
        {
            if (_finished) return;
            _finished = true;
            _running = false;
            GermanTts.Stop();
            int points = Listato.ErrorPoints(_sheet, _ans, out int fives);
            bool pass = Listato.Passed(points, fives, _mode.MaxErrors);
            for (int i = 0; i < _sheet.Count; i++) Srs.Record(_sheet[i].id, _sheet[i].Right(_ans[i]), false);
            Srs.ExamDone(points, pass);
            Gamify.ExamFinished(pass ? Mathf.Min(points, 3) : 99);
            ExamHistory.Add(_sheet, _ans, points, _used, _mode.MaxErrors, !pass, _num);
            Challenge.Submit(true);
            var sheet = _sheet; var ans = _ans; var num = _num; var mode = _mode; float used = _used;
            App.I.Go(() => new ExamResultPage(sheet, ans, false, used, mode.MaxErrors, num), false);
        }
    }

    // ------------------------------------------------------------------ result (app style, user's language)
    public class ExamResultPage : Page
    {
        readonly List<Stmt> _sheet;
        readonly int[] _ans;
        readonly string[] _num;
        readonly float _used;
        readonly int _maxErrors;

        public ExamResultPage(List<Stmt> sheet, int[] ans, bool timeUp, float used, int maxErrors = 10, string[] num = null)
        { _sheet = sheet; _ans = ans; _used = used; _maxErrors = maxErrors; _num = num; }

        public override void Build(VisualElement root)
        {
            int points = Listato.ErrorPoints(_sheet, _ans, out int fives);
            bool pass = Listato.Passed(points, fives, _maxErrors);
            if (pass) Sfx.Right(); else Sfx.Wrong();

            Chrome.TopBar(root, Lang.T("result"), () => App.I.GoHome());
            var sc = U.Scroll(root);
            var c = sc.contentContainer;
            c.style.paddingLeft = 50; c.style.paddingRight = 50; c.style.paddingBottom = 40;

            var head = U.Col(c, "card", pass ? "verdict-ok" : "verdict-ko");
            head.style.alignItems = Align.Center;
            U.It(head, pass ? "BESTANDEN" : "NICHT BESTANDEN", "title");
            U.T(head, pass ? Lang.T("passed") : Lang.T("failed"), "h2");
            int m = Mathf.FloorToInt(_used / 60), s = Mathf.FloorToInt(_used % 60);
            U.T(head, Lang.T("errors_time", points + " / " + _maxErrors, m + ":" + s.ToString("00")), "subtitle");
            if (fives >= 2) U.T(head, Lang.T("two_fives"), "red", "bold");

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
                    U.B(up, Lang.T("go_premium"), () => App.I.Go(() => new PaywallPage()), "btn-gold", "btn-small");
                }
            }
            if (points > 0) U.T(c, Lang.T("your_errors"), "h2").style.marginTop = 20;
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
                string typed = st.IsNumber && _num != null && i < _num.Length && !string.IsNullOrEmpty(_num[i]) ? _num[i] : null;
                U.T(col, st.IsNumber ? Lang.T("you_answered", typed ?? "-", st.z) : Lang.T("you_answered", Mcq.Answer(_ans[i]), st.Letters), "bold", "red").style.marginTop = 8;
                U.T(col, Lang.T("points_n", st.p), "small", "muted");
                QuestionText.ShowExplanation(col, st);
            }
        }
    }
}

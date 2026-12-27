using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    /// <summary>Free limits and best results of the hazard-perception part.</summary>
    public static class HazardStats
    {
        public const int PassMark = 44, MaxPoints = 75, FreeClipsPerDay = 3;
        static string Today => DateTime.Now.ToString("yyyyMMdd", System.Globalization.CultureInfo.InvariantCulture);
        static int UsedToday => PlayerPrefs.GetString("pa_hz_day", "") == Today ? PlayerPrefs.GetInt("pa_hz_n", 0) : 0;
        public static int FreeLeft => Mathf.Max(0, FreeClipsPerDay - UsedToday);
        public static bool CanPlay => Premium.Has || FreeLeft > 0;
        public static void Played() { int n = UsedToday + 1; PlayerPrefs.SetString("pa_hz_day", Today); PlayerPrefs.SetInt("pa_hz_n", n); PlayerPrefs.SetInt("pa_hz_total", Total + 1); PlayerPrefs.Save(); }
        public static int Total => PlayerPrefs.GetInt("pa_hz_total", 0);
        public static int Best { get => PlayerPrefs.GetInt("pa_hz_best", -1); set { if (value > Best) { PlayerPrefs.SetInt("pa_hz_best", value); PlayerPrefs.Save(); } } }
        /// <summary>Average points (0..5) of one kind of hazard, -1 = never played.</summary>
        public static float Average(string type) { int n = PlayerPrefs.GetInt("pa_hzn_" + type, 0); return n == 0 ? -1 : PlayerPrefs.GetInt("pa_hzs_" + type, 0) / (float)n; }
        public static void Record(string type, int points)
        {
            PlayerPrefs.SetInt("pa_hzn_" + type, PlayerPrefs.GetInt("pa_hzn_" + type, 0) + 1);
            PlayerPrefs.SetInt("pa_hzs_" + type, PlayerPrefs.GetInt("pa_hzs_" + type, 0) + points); PlayerPrefs.Save();
        }
        /// <summary>The kind to train next: never played or weakest first.</summary>
        public static string Next(System.Random r) => HazardScene.All.OrderBy(t => Average(t)).ThenBy(_ => r.Next()).First();
    }

    /// <summary>Menu of the hazard-perception part: explanation, endless practice, the 14-clip mock test, results by kind.</summary>
    public class HazardMenuPage : Page
    {
        public override void Build(VisualElement root)
        {
            Chrome.TopBar(root, Lang.T("hazard"));
            var c = U.Scroll(root).contentContainer;
            c.style.paddingLeft = 60; c.style.paddingRight = 60; c.style.paddingBottom = 50;

            var row = U.Row(c, "wrap"); row.style.justifyContent = Justify.Center;
            var left = U.Col(row, "card"); left.style.width = 780; left.style.marginRight = 16; left.style.marginLeft = 16;
            U.T(left, Lang.T("hz_how"), "h2");
            foreach (var k in new[] { "hz_1", "hz_2", "hz_3", "hz_4" }) U.T(left, "- " + Lang.T(k), "ex-text");
            var right = U.Col(row, "card", "card-hl"); right.style.width = 780; right.style.marginRight = 16; right.style.marginLeft = 16;
            U.T(right, Lang.T("hz_practice"), "h2"); U.T(right, Lang.T("hz_practice_sub"), "ex-text", "muted");
            var b1 = U.IB(right, "play", Lang.T("hz_practice_go"), () => Practice(HazardStats.Next(new System.Random())), "btn-green"); b1.style.marginTop = 14;
            if (!Premium.Has) U.T(right, Lang.T("hz_free", HazardStats.FreeLeft), "small", "gold");
            U.T(right, Lang.T("hz_mock"), "h2").style.marginTop = 20; U.T(right, Lang.T("hz_mock_sub"), "ex-text", "muted");
            U.IB(right, Premium.Has ? "exam" : "lock", Lang.T("hz_mock_go"), () => Mock(-1), "btn-primary").style.marginTop = 14;
            if (HazardStats.Best >= 0) U.T(right, Lang.T("hz_best", HazardStats.Best, HazardStats.MaxPoints), "bold", "gold").style.marginTop = 8;

            U.T(c, Lang.T("hz_kinds"), "h2").style.marginTop = 18;
            var grid = U.Row(c, "wrap"); grid.style.justifyContent = Justify.Center;
            foreach (var type in HazardScene.All)
            {
                var ty = type; float av = HazardStats.Average(type);
                var b = U.B(grid, Lang.T("hz_" + type) + (av < 0 ? "" : "  ·  " + av.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) + " / 5"), () => Practice(ty), av < 0 ? "btn-ghost" : av >= 3 ? "btn-green" : "btn-primary", "btn-small");
                b.style.width = 520; b.style.marginBottom = 10; b.style.whiteSpace = WhiteSpace.Normal;
            }
            U.T(c, Lang.T("hz_note"), "small", "muted", "wraptext").style.marginTop = 14;
        }

        public static void Practice(string type)
        {
            if (!HazardStats.CanPlay) { App.I.Go(() => new PaywallPage(Lang.T("hz_limit", HazardStats.FreeClipsPerDay))); return; }
            App.I.Go(() => new HazardPlayPage(new List<string[]> { new[] { type } }, false, -1), false);
        }

        /// <summary>mcq = right answers of part one when the learner comes from the exam simulator, else -1.</summary>
        public static void Mock(int mcq)
        {
            if (!Premium.Has) { App.I.Go(() => new PaywallPage(Lang.T("hz_mock_premium"))); return; }
            App.I.Go(() => new HazardPlayPage(HazardScene.MockClips(new System.Random()), true, mcq), false);
        }
    }

    /// <summary>Plays the clips. Touching anywhere on the picture is a click; every click leaves a small flag.</summary>
    public class HazardPlayPage : Page
    {
        readonly List<string[]> _clips; readonly bool _mock; readonly int _mcq;
        readonly System.Random _r = new System.Random();
        readonly List<(string[] types, int[] points)> _results = new List<(string[], int[])>();
        readonly List<float> _clicks = new List<float>();
        int _i; int _seed; HazardScene _scene; VisualElement _root, _flags, _bar; Label _count; float _wait; bool _over, _replay;

        public HazardPlayPage(List<string[]> clips, bool mock, int mcq) { _clips = clips; _mock = mock; _mcq = mcq; _seed = _r.Next(1, 1000000); }
        public override bool Busy => true;
        public override bool Transparent => true;
        public override void OnHide() { Time.timeScale = 1f; Drop(); }
        void Drop() { if (_scene != null) _scene.Close(); _scene = null; }

        public override bool OnBack()
        {
            if (!_mock || _over) return false;
            App.I.Dialog(Lang.T("exit_exam"), Lang.T("exit_exam_body"), (Lang.T("cancel"), null, ""), (Lang.T("exit"), () => { _over = true; App.I.Back(); }, "btn-red"));
            return true;
        }

        public override void Build(VisualElement root) { _root = root; root.style.flexGrow = 1; Load(); }

        void Load()
        {
            Drop(); _root.Clear(); _clicks.Clear(); _replay = false;
            var view = U.El(_root); view.style.position = Position.Absolute; view.style.left = 0; view.style.right = 0; view.style.top = 0; view.style.bottom = 0;
            view.style.backgroundColor = Color.black;
            _scene = new GameObject("HazardScene").AddComponent<HazardScene>();
            _scene.Begin(view, _clips[_i], _seed + _i * 101);
            view.RegisterCallback<PointerDownEvent>(_ => Click());

            var top = U.RowLtr(_root); top.pickingMode = PickingMode.Ignore; top.style.position = Position.Absolute; top.style.left = 24; top.style.right = 24; top.style.top = 18; top.style.justifyContent = Justify.SpaceBetween;
            var lab = U.It(top, _mock ? Lang.T("hz_clip", _i + 1, _clips.Count) : Lang.T("hazard"), "hud-pill", "h2"); lab.pickingMode = PickingMode.Ignore; lab.style.marginBottom = 0;
            U.B(top, Lang.T("exit"), () => { if (!OnBack()) App.I.Back(); }, "btn-red", "btn-small");

            _flags = U.RowLtr(_root); _flags.pickingMode = PickingMode.Ignore; _flags.style.position = Position.Absolute; _flags.style.left = 40; _flags.style.right = 40; _flags.style.bottom = 34; _flags.style.height = 60;
            var track = U.El(_root); track.pickingMode = PickingMode.Ignore; track.style.position = Position.Absolute; track.style.left = 40; track.style.right = 40; track.style.bottom = 18; track.style.height = 8; track.style.backgroundColor = new Color(1, 1, 1, 0.25f);
            _bar = U.El(track); _bar.style.height = 8; _bar.style.width = 0; _bar.style.backgroundColor = U.Hex("7DD3FC");

            _count = U.It(_root, "3", "title"); _count.pickingMode = PickingMode.Ignore; _count.style.position = Position.Absolute; _count.style.left = 0; _count.style.right = 0; _count.style.top = new Length(36, LengthUnit.Percent);
            _count.style.unityTextAlign = TextAnchor.MiddleCenter; _count.style.fontSize = 150; _count.style.color = Color.white;
            _wait = 3f;
            if (ShotMode.Active) { _wait = 0.01f; _scene.Jump(_scene.Windows[0].T0 + 0.6f); }
        }

        void Click()
        {
            if (_scene == null || !_scene.Playing || _replay || _scene.Finished) return;
            _clicks.Add(_scene.Now); Sfx.Click();
            Flag(_flags, "F97316");
        }
        static void Flag(VisualElement row, string color)
        {
            var f = U.El(row); f.pickingMode = PickingMode.Ignore; f.style.width = 26; f.style.height = 34; f.style.marginRight = 10; f.style.backgroundColor = U.Hex(color); f.style.borderLeftWidth = 5; f.style.borderLeftColor = Color.white;
        }

        public override void Tick(float dt)
        {
            Gamify.StudyTick(dt);
            if (_scene == null || _over) return;
            if (_wait > 0)
            {
                _wait -= Mathf.Min(dt, 0.1f);
                _count.text = Mathf.CeilToInt(Mathf.Max(0.01f, _wait)).ToString();
                if (_wait <= 0) { _count.style.display = DisplayStyle.None; _scene.Playing = true; }
                return;
            }
            _bar.style.width = Length.Percent(100f * _scene.Now / _scene.Length);
            if (ShotMode.Active && _scene.Now > _scene.Windows[0].T0 + 2.1f) _scene.Playing = false;
            if (_scene.Finished && _scene.Playing) { _scene.Playing = false; if (_replay) Panel(null); else End(); }
        }

        void End()
        {
            var pts = HazardScene.Score(_scene.Windows, _clicks, out bool cheat);
            for (int k = 0; k < pts.Length; k++) HazardStats.Record(_scene.Windows[k].Type, pts[k]);
            HazardStats.Played(); Gamify.Answered(pts.Sum() >= 3 * pts.Length);
            _results.Add((_clips[_i], pts));
            if (!_mock) { Panel(cheat ? Lang.T("hz_cheat") : null); return; }
            _i++;
            if (_i < _clips.Count) { Load(); return; }
            _over = true; Drop();
            var res = _results; int mcq = _mcq;
            App.I.Go(() => new HazardResultPage(res, mcq), false);
        }

        /// <summary>After a practice clip: points, the timeline with the scoring window and the learner's clicks, watch again.</summary>
        void Panel(string note)
        {
            var w = _scene.Windows[0]; int p = _results.Count > 0 ? _results[_results.Count - 1].points[0] : 0;
            var ov = U.El(_root, "overlay"); var d = U.Col(ov, "dialog"); d.style.width = 1300; d.style.alignItems = Align.Center;
            U.T(d, Lang.T("hz_points", p, 5), "title").style.color = U.Hex(p >= 3 ? "6EDC96" : p > 0 ? "FCD34D" : "FF8282");
            U.T(d, note ?? Lang.T(p == 5 ? "hz_r5" : p > 0 ? "hz_r3" : _clicks.Any(x => x < w.T0 && x > w.T0 - 4f) ? "hz_early" : _clicks.Any(x => x >= w.T1) ? "hz_late" : "hz_none"), "ex-text", "wraptext").style.unityTextAlign = TextAnchor.MiddleCenter;
            U.T(d, Lang.T("hz_" + w.Type) + ". " + Lang.T("hzx_" + w.Type), "ex-text", "wraptext", "gold").style.unityTextAlign = TextAnchor.MiddleCenter;
            Timeline(d, _scene, _clicks);
            var row = U.Row(d, "wrap"); row.style.justifyContent = Justify.Center; row.style.marginTop = 16;
            U.IB(row, "review", Lang.T("hz_again"), () => { ov.RemoveFromHierarchy(); _replay = true; _scene.Jump(Mathf.Max(0, w.T0 - 3f)); _scene.Playing = true; Mark(w); }, "btn-ghost");
            U.IB(row, "forward", Lang.T("hz_next"), () =>
            {
                if (!HazardStats.CanPlay) { App.I.Go(() => new PaywallPage(Lang.T("hz_limit", HazardStats.FreeClipsPerDay)), false); return; }
                _seed = _r.Next(1, 1000000); _clips[0] = new[] { HazardStats.Next(_r) }; Load();
            }, "btn-green");
        }

        /// <summary>Replay: a label shows live how many points a click would give now.</summary>
        void Mark(HazardWindow w)
        {
            var l = U.It(_root, "", "title"); l.pickingMode = PickingMode.Ignore; l.style.position = Position.Absolute; l.style.left = 0; l.style.right = 0; l.style.top = 90; l.style.unityTextAlign = TextAnchor.MiddleCenter; l.style.fontSize = 84;
            l.schedule.Execute(() =>
            {
                if (_scene == null || !_scene.Playing) { l.text = ""; return; }
                int p = w.Points(_scene.Now); l.text = p > 0 ? "+" + p : ""; l.style.color = U.Hex(p >= 4 ? "6EDC96" : p >= 2 ? "FCD34D" : "FF8282");
            }).Every(50);
        }

        static void Timeline(VisualElement parent, HazardScene s, List<float> clicks)
        {
            var t = U.El(parent); t.style.width = 1100; t.style.height = 74; t.style.marginTop = 14; t.languageDirection = LanguageDirection.LTR;
            void Seg(float a, float b, Color c, float top, float h, string txt = null)
            {
                var e = U.El(t); e.style.position = Position.Absolute; e.style.left = Length.Percent(100 * a / s.Length); e.style.width = Length.Percent(Mathf.Max(0.35f, 100 * (b - a) / s.Length)); e.style.top = top; e.style.height = h; e.style.backgroundColor = c;
            }
            Seg(0, s.Length, new Color(1, 1, 1, 0.18f), 34, 18);
            var cols = new[] { "22C55E", "84CC16", "EAB308", "F97316", "EF4444" };
            foreach (var w in s.Windows) for (int k = 0; k < 5; k++) Seg(Mathf.Lerp(w.T0, w.T1, k / 5f), Mathf.Lerp(w.T0, w.T1, (k + 1) / 5f), U.Hex(cols[k]), 28, 30);
            foreach (var x in clicks) Seg(x, x, Color.white, 6, 62);
        }
    }

    /// <summary>Result of the 14-clip test (and of the whole test when part one was done before).</summary>
    public class HazardResultPage : Page
    {
        readonly List<(string[] types, int[] points)> _res; readonly int _mcq;
        public HazardResultPage(List<(string[] types, int[] points)> res, int mcq) { _res = res; _mcq = mcq; HazardStats.Best = res.Sum(x => x.points.Sum()); }

        public override void Build(VisualElement root)
        {
            int total = _res.Sum(x => x.points.Sum()); bool pass = total >= HazardStats.PassMark, all = pass && (_mcq < 0 || _mcq >= 43);
            if (all) { Sfx.Right(); Fx.Confetti(); } else Sfx.Wrong();
            Chrome.TopBar(root, Lang.T("result"), () => App.I.GoHome());
            var c = U.Scroll(root).contentContainer; c.style.paddingLeft = 60; c.style.paddingRight = 60; c.style.paddingBottom = 40;
            var head = U.Col(c, "card", all ? "verdict-ok" : "verdict-ko"); head.style.alignItems = Align.Center;
            U.T(head, Lang.T(all ? "passed" : "failed"), "title");
            if (_mcq >= 0) U.T(head, Lang.T("part1_score", _mcq), "h2", _mcq >= 43 ? "gold" : "red");
            U.T(head, Lang.T("part2_score", total), "h2", pass ? "gold" : "red");
            var btns = U.Row(c, "wrap"); btns.style.justifyContent = Justify.Center;
            U.IB(btns, "review", Lang.T("hz_mock_go"), () => { App.I.GoHome(); HazardMenuPage.Mock(-1); }, "btn-primary");
            U.IB(btns, "home", Lang.T("home"), () => App.I.GoHome());
            int n = 1;
            foreach (var (types, points) in _res)
            {
                var r = U.Row(c, "card"); r.style.alignItems = Align.Center; r.style.justifyContent = Justify.SpaceBetween;
                var l = U.T(r, n++ + ". " + string.Join(" + ", types.Select(t => Lang.T("hz_" + t))), "ex-text", "wraptext"); l.style.flexShrink = 1; l.style.flexGrow = 1;
                U.It(r, string.Join(" + ", points) + " / " + points.Length * 5, "h2").style.color = U.Hex(points.Sum() >= 3 * points.Length ? "6EDC96" : "FF8282");
            }
        }
    }

    /// <summary>The silent video of the last three exam questions, over the current page; can be watched as often as wanted.</summary>
    public static class VideoOverlay
    {
        public static void Show(string clip)
        {
            GermanTts.Stop();
            var ov = U.El(App.I.Overlay); ov.pickingMode = PickingMode.Position;
            ov.style.position = Position.Absolute; ov.style.left = 0; ov.style.right = 0; ov.style.top = 0; ov.style.bottom = 0; ov.style.backgroundColor = Color.black;
            var scene = new GameObject("CaseVideo").AddComponent<HazardScene>();
            scene.Begin(ov, new[] { clip }, 5, true); scene.Playing = true;
            var row = U.RowLtr(ov); row.style.position = Position.Absolute; row.style.left = 0; row.style.right = 0; row.style.bottom = 24; row.style.justifyContent = Justify.Center;
            U.IB(row, "review", Lang.T("hz_again"), () => { scene.Jump(0); scene.Playing = true; }, "btn-small");
            bool open = true;
            U.IB(row, "check", Lang.T("video_close"), () => { if (!open) return; open = false; scene.Close(); ov.RemoveFromHierarchy(); }, "btn-green", "btn-small");
            ov.RegisterCallback<DetachFromPanelEvent>(_ => { if (open) { open = false; if (scene != null) scene.Close(); } });
        }

        public static void Button(VisualElement parent, Stmt s)
        {
            var b = U.IB(parent, "play", Lang.T("video_watch"), () => Show(s.v), "btn-gold", "btn-small"); b.style.alignSelf = Align.FlexStart; b.style.marginBottom = 10;
        }
    }
}

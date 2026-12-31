using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    /// <summary>
    /// First launch, right after the language: one question (when is the exam) and a personal plan with the offer.
    /// The free path is always one tap away and clearly labelled; nothing is bought without the store sheet.
    /// </summary>
    public class OnboardPage : Page
    {
        public static bool Done
        {
            get => PlayerPrefs.GetInt("pa_onboarded", 0) == 1;
            set { PlayerPrefs.SetInt("pa_onboarded", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        int _step;

        public override void OnHide() { Premium.Changed -= OnBought; }
        void OnBought() { if (Premium.Has) Finish(); }

        void Finish()
        {
            Premium.Changed -= OnBought;
            Done = true;
            App.I.GoHome();
        }

        public override bool OnBack() { Finish(); return true; }

        public override void Build(VisualElement root)
        {
            Premium.Changed -= OnBought;
            Premium.Changed += OnBought;
            var sc = U.Scroll(root);
            var c = sc.contentContainer;
            c.style.paddingLeft = 90; c.style.paddingRight = 90; c.style.paddingTop = 30; c.style.paddingBottom = 40;
            c.style.alignItems = Align.Center;
            if (_step == 0) AskDate(c); else PlanAndOffer(c);
        }

        void AskDate(VisualElement c)
        {
            U.Icon(c, "calendar", 96, U.Hex("6EA8FF"));
            var t = U.T(c, Lang.T("onb_title"), "title", "wraptext"); t.style.unityTextAlign = TextAnchor.MiddleCenter;
            var s = U.T(c, Lang.T("onb_sub"), "muted", "wraptext"); s.style.unityTextAlign = TextAnchor.MiddleCenter; s.style.marginBottom = 20;
            Choice(c, Lang.T("onb_soon"), 25);
            Choice(c, Lang.T("onb_mid"), 60);
            Choice(c, Lang.T("onb_unknown"), -1);
        }

        void Choice(VisualElement c, string text, int days)
        {
            var b = U.B(c, text, () =>
            {
                Sfx.Click();
                if (days > 0) Reminder.ExamDate = System.DateTime.Now.Date.AddDays(days).ToString("yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture);
                _step = 1;
                App.I.Rebuild();
            }, "btn-primary");
            b.style.width = 760; b.style.height = 100; b.style.marginTop = 12;
        }

        void PlanAndOffer(VisualElement c)
        {
            var t = U.T(c, Lang.T("onb_plan_title"), "title", "wraptext"); t.style.unityTextAlign = TextAnchor.MiddleCenter;

            var plan = U.Col(c, "card");
            plan.style.width = 900;
            int days = Reminder.DaysToExam();
            int total = Listato.All.Count;
            if (days > 0) Line(plan, "calendar", Lang.T("days_to_exam", days) + " · " + Lang.T("plan_per_day", Mathf.CeilToInt(total / (float)days)));
            Line(plan, "check", Lang.T("pf_chapters"));
            Line(plan, "exam", Lang.T("onb_exam_like"));
            Line(plan, "language", Lang.T("onb_your_lang"));

            // the offer: the 3-month pass, a single payment that fits the time people study
            var offer = U.Col(c, "card", "card-hl");
            offer.style.width = 900; offer.style.alignItems = Align.Center;
            U.T(offer, Lang.T("recommended"), "gold", "bold");
            U.T(offer, Lang.T("plan_pass"), "h2");
            U.It(offer, Premium.Price(Premium.Pass3M, "€11,99"), "title");
            var ps = U.T(offer, Lang.T("plan_pass_sub") + "\n" + Lang.T("pass_value"), "muted", "wraptext"); ps.style.unityTextAlign = TextAnchor.MiddleCenter;
            var buy = U.B(offer, Lang.T("onb_get_pass"), () => Premium.Buy(Premium.Pass3M), "btn-gold");
            buy.style.width = 640; buy.style.height = 100; buy.style.fontSize = 38;
            var life = U.B(offer, Lang.T("plan_lifetime") + " · " + Premium.Price(Premium.Lifetime, "€19,99"), () => Premium.Buy(Premium.Lifetime), "btn-ghost");
            life.style.marginTop = 8;
            PaywallPage.Legal(c, Lang.T("premium_note"));

            var free = U.B(c, Lang.T("onb_free"), Finish, "btn-ghost");
            free.style.marginTop = 10; free.style.width = 640;
        }

        static void Line(VisualElement parent, string icon, string text)
        {
            var r = U.Row(parent);
            r.style.marginBottom = 8; r.style.alignItems = Align.Center;
            U.Icon(r, icon, 36, U.Hex("6EDC96"));
            var l = U.T(r, text, "ex-text", "wraptext");
            l.style.marginLeft = 14; l.style.flexShrink = 1;
        }
    }
}

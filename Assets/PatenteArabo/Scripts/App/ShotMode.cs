using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    /// <summary>
    /// Store screenshots on the iOS simulator / Android emulator: the build script starts the app with
    /// PA_SHOT=home|study|exam|langs|chapters|glossary|progress (and optional PA_LANG, PA_COURSE) and the app opens that page.
    /// Without the variable (every real user) nothing happens.
    /// </summary>
    public static class ShotMode
    {
        public static bool Active { get; private set; }
        public static string Name { get; private set; }

        /// <summary>From the environment (iOS simulator) or, on Android, from the start command: am start -e PA_SHOT exam -e PA_LANG de.</summary>
        static string Param(string key)
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            try
            {
                using (var up = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
                using (var act = up.GetStatic<AndroidJavaObject>("currentActivity"))
                using (var intent = act.Call<AndroidJavaObject>("getIntent"))
                    return intent.Call<string>("getStringExtra", key);
            }
            catch (Exception) { return null; }
#else
            return Environment.GetEnvironmentVariable(key);
#endif
        }

        public static void Run()
        {
            string shot = Param("PA_SHOT");
            if (string.IsNullOrEmpty(shot)) return;
            Active = true; Name = shot;
            PlayerPrefs.SetInt("pa_trial_shown", 1);
            Lang.Set(Param("PA_LANG") ?? "en");
            var course = Param("PA_COURSE");
            if (!string.IsNullOrEmpty(course)) Course.Id = course;
            switch (shot)
            {
                case "study": App.I.Go(() => new StudyPage(StudyPage.Source.Chapter, Listato.Chapters.Length > 4 ? Listato.Chapters[4].n : Listato.Chapters[0].n)); break;
                case "exam":
                    App.I.Go(() => { var p = new ExamPage(new ExamOptions { Translation = !Lang.IsBase, Name = "SAM TAYLOR", Mode = Course.DefaultMode }); p.ShotQuestions(); return p; });
                    break;
                case "number": case "overview":
                    string what = shot;
                    App.I.Go(() => { var p = new ExamPage(new ExamOptions { Translation = !Lang.IsBase, Name = "SAM TAYLOR", Mode = Course.DefaultMode }); p.ShotQuestions(what); return p; });
                    break;
                case "way": App.I.Go(() => new TheoryPage(0)); break;
                case "lessons": App.I.Go(() => new TheoryPage(1)); break;
                case "langs": App.I.Go(() => new LanguagePage(false)); break;
                case "langs2":   // same list scrolled to the end (font check for the last scripts)
                    App.I.Go(() => new LanguagePage(false));
                    var doc = App.I.GetComponent<UIDocument>();
                    doc.rootVisualElement.schedule.Execute(() =>
                        doc.rootVisualElement.Query<ScrollView>().ForEach(sv => sv.scrollOffset = new Vector2(0, 100000))).StartingIn(2500);
                    break;
                case "chapters": App.I.Go(() => new ChaptersPage()); break;
                case "glossary": App.I.Go(() => new GlossaryPage()); break;
                case "progress": App.I.Go(() => new ProgressPage()); break;
                case "paywall": App.I.Go(() => new PaywallPage()); break;
                case "profile": App.I.Go(() => new ProfilePage()); break;
                case "drive":
                case "driveview": App.I.Go(() => new DrivePage()); break;
                case "settings": App.I.Go(() => new SettingsPage()); break;
                case "propaywall": App.I.Go(() => new ProPaywallPage()); break;
                case "examintro": App.I.Go(() => new ExamIntroPage()); break;
                case "daily": App.I.Go(() => new QuickQuizPage(QuickQuizPage.Mode.Daily)); break;
                case "traps": App.I.Go(() => new QuickQuizPage(QuickQuizPage.Mode.Traps)); break;
                case "timeattack": App.I.Go(() => new QuickQuizPage(QuickQuizPage.Mode.TimeAttack)); break;
                case "signs": App.I.Go(() => new SignsPage()); break;
                case "search": App.I.Go(() => new SearchPage()); break;
                case "vocab": App.I.Go(() => new VocabPage()); break;
                case "badges": App.I.Go(() => new BadgesPage()); break;
                case "hazard": App.I.Go(() => new HazardMenuPage()); break;
                case "hzresult": App.I.Go(() => new HazardResultPage(HazardScene.MockClips(new System.Random(3)).Select((x, i) => (x, x.Select((_, k) => new[] { 5, 4, 3, 5, 4, 2, 5 }[(i + k) % 7]).ToArray())).ToList(), 47)); break;
                case "examday": App.I.Go(() => new ExamDayPage()); break;
                case "safety": App.I.Go(() => new SafetyPage()); break;
                case "info": App.I.Go(() => new InfoPage()); break;
                case "more": App.I.Go(() => new MorePage()); break;
                default:
                    if (shot.StartsWith("hz_")) { var ty = shot.Substring(3); App.I.Go(() => new HazardPlayPage(new System.Collections.Generic.List<string[]> { new[] { ty } }, false, -1)); break; }
                    App.I.GoHome(); break;
            }
        }
    }
}

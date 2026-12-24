using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    /// <summary>
    /// The answer options of a German code question (A, B, C, D, one or more right), shared by every mode:
    /// study, quick games, drive mode and the exam result.
    /// </summary>
    public static class Mcq
    {
        /// <summary>The translation of the question split in parts: [question, A, B, C, D] (null when there is none yet).</summary>
        public static string[] Parts(Stmt s, out bool machine)
        {
            var tr = QuestionText.Translation(s, out machine);
            if (string.IsNullOrEmpty(tr)) return null;
            return tr.Split('\n');
        }

        public static string PartOption(string[] parts, int option) =>
            parts != null && option + 1 < parts.Length ? parts[option + 1].Trim() : null;

        /// <summary>Points of the question and the reminder that several answers can be right (the real exam does not say how many).</summary>
        public static string Expected(Stmt s)
        {
            string de = s.p + " Punkte  ·  Eine oder mehrere Antworten können richtig sein";
            return Lang.IsBase ? de : Lang.T("points_n", s.p) + "  ·  " + Lang.T("n_answers");
        }

        /// <summary>
        /// Draws the options. sel = chosen options (bit mask). reveal = show right (green) and wrong choices (red).
        /// toggle is called with the option index when the learner taps one (ignored when reveal is true).
        /// </summary>
        public static VisualElement Options(VisualElement parent, Stmt s, int sel, bool reveal, Action<int> toggle, bool showTr, float fontSize = 34)
        {
            var box = U.Col(parent, "mcq");
            string[] parts = showTr && !Lang.IsBase ? Parts(s, out _) : null;
            int n = s.o != null ? s.o.Length : 0;
            for (int i = 0; i < n; i++)
            {
                int ii = i;
                bool chosen = (sel & (1 << i)) != 0;
                var row = new Button(() => { if (!reveal) { Sfx.Click(); toggle?.Invoke(ii); } });
                row.AddToClassList("mcq-opt");
                row.languageDirection = LanguageDirection.LTR;
                if (reveal)
                {
                    if (s.IsRight(i)) row.AddToClassList("mcq-right");
                    else if (chosen) row.AddToClassList("mcq-wrong");
                }
                else if (chosen) row.AddToClassList("mcq-on");
                box.Add(row);

                var letter = new Label(Stmt.Letter(i));
                letter.AddToClassList("mcq-letter");
                if (chosen) letter.AddToClassList("mcq-letter-on");
                row.Add(letter);

                var col = U.Col(row);
                col.style.flexGrow = 1; col.style.flexShrink = 1;
                var fr = U.It(col, s.o[i], "mcq-text");
                fr.style.fontSize = fontSize;
                var tr = PartOption(parts, i);
                if (!string.IsNullOrEmpty(tr)) { var t = U.T(col, tr, "mcq-tr"); t.style.fontSize = fontSize * 0.82f; }

                if (reveal && (s.IsRight(i) || chosen))
                    U.Icon(row, s.IsRight(i) ? "check" : "cross", 44, s.IsRight(i) ? U.Hex("22C55E") : U.Hex("EF4444"));
            }
            return box;
        }

        /// <summary>The question title with its translation (when the learner reads another language).</summary>
        public static void Question(VisualElement parent, Stmt s, bool showTr, string frClass = "it-text")
        {
            U.It(parent, s.it, frClass);
            if (!showTr || Lang.IsBase) return;
            var parts = Parts(s, out bool machine);
            if (parts != null && parts.Length > 0) U.T(parent, parts[0], "tr-text");
        }

        /// <summary>Gets a phone translation of the question and its options when no hand-made one exists, then calls back.</summary>
        public static void EnsureTranslation(Stmt s, Action ready)
        {
            if (Lang.IsBase || QuestionText.Translation(s, out _) != null || !Lang.Info.MlKit) return;
            QuestionText.RequestMachine(s, res => { if (res != null) ready?.Invoke(); });
        }

        /// <summary>The German text sent to the voice and to the phone translator: question then options, one per line.</summary>
        public static string Full(Stmt s)
        {
            var sb = new System.Text.StringBuilder(s.it);
            if (s.o != null) foreach (var o in s.o) sb.Append('\n').Append(o);
            return sb.ToString();
        }

        /// <summary>The text read aloud: question, then "Antwort A: ...".</summary>
        public static string Spoken(Stmt s)
        {
            var sb = new System.Text.StringBuilder(s.it);
            if (s.o != null) for (int i = 0; i < s.o.Length; i++) sb.Append(". Antwort ").Append(Stmt.Letter(i)).Append(" : ").Append(s.o[i]);
            return sb.ToString();
        }

        public static string Answer(int mask) => mask == 0 ? "-" : Stmt.MaskLetters(mask);
    }
}

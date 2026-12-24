package com.memo.patente;

import android.app.Activity;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;

import com.google.mlkit.common.model.DownloadConditions;
import com.google.mlkit.nl.translate.TranslateLanguage;
import com.google.mlkit.nl.translate.Translation;
import com.google.mlkit.nl.translate.Translator;
import com.google.mlkit.nl.translate.TranslatorOptions;

import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Locale;

/** Small bridge used by the Unity app: on-device translation (ML Kit) and Italian text-to-speech. */
public class Native {
    public interface Callback { void done(String result); }

    // ---------------- translation ----------------
    private static final HashMap<String, Translator> translators = new HashMap<>();

    public static boolean supports(String tag) {
        return TranslateLanguage.fromLanguageTag(tag) != null;
    }

    public static void translate(final String source, final String text, final String target, final Callback cb) {
        try {
            String src = TranslateLanguage.fromLanguageTag(source);
            String tgt = TranslateLanguage.fromLanguageTag(target);
            if (src == null || tgt == null) { cb.done(null); return; }
            String key = src + ">" + tgt;
            Translator t = translators.get(key);
            if (t == null) {
                TranslatorOptions o = new TranslatorOptions.Builder()
                        .setSourceLanguage(src)
                        .setTargetLanguage(tgt)
                        .build();
                t = Translation.getClient(o);
                translators.put(key, t);
            }
            final Translator tr = t;
            tr.downloadModelIfNeeded(new DownloadConditions.Builder().build())
                    .addOnSuccessListener(v -> lines(tr, text.split("\n", -1), 0, new StringBuilder(), cb))
                    .addOnFailureListener(e -> cb.done(null));
        } catch (Throwable e) {
            cb.done(null);
        }
    }

    // ML Kit starts its native library at the first translation. When two translators did that at the same moment
    // (question de>tr and explanation en>tr) the library stopped the whole app ("init_google ... Check failed").
    // So the first translation runs alone; the others wait until it has finished.
    private static final ArrayDeque<Runnable> waiting = new ArrayDeque<>();
    private static boolean engineReady, engineStarting;

    private static void run(final Translator tr, final String text, final Callback cb) {
        synchronized (waiting) {
            if (!engineReady) {
                if (engineStarting) { waiting.add(() -> run(tr, text, cb)); return; }
                engineStarting = true;
            }
        }
        try {
            tr.translate(text)
                    .addOnSuccessListener(r -> { finished(true); cb.done(r); })
                    .addOnFailureListener(e -> { finished(false); cb.done(null); });
        } catch (Throwable e) {
            finished(false);
            cb.done(null);
        }
    }

    // ML Kit drops the line breaks, so the question and its answers came back as one sentence: line by line instead
    private static void lines(final Translator tr, final String[] parts, final int i, final StringBuilder out, final Callback cb) {
        if (i == parts.length) { cb.done(out.toString()); return; }
        Callback next = r -> {
            if (r == null) { cb.done(null); return; }
            if (i > 0) out.append('\n');
            out.append(r.replace('\n', ' '));
            lines(tr, parts, i + 1, out, cb);
        };
        if (parts[i].trim().isEmpty()) next.done("");
        else run(tr, parts[i], next);
    }

    private static void finished(boolean ok) {
        Runnable[] next;
        synchronized (waiting) {
            if (engineReady) return;
            engineStarting = false;
            if (ok) {
                engineReady = true;
                next = waiting.toArray(new Runnable[0]);
                waiting.clear();
            } else {
                Runnable one = waiting.poll();   // not started yet: again one at a time
                next = one == null ? new Runnable[0] : new Runnable[] { one };
            }
        }
        for (Runnable r : next) r.run();
    }

    // ---------------- Italian speech ----------------
    private static TextToSpeech tts;
    private static boolean ready;
    private static String pendingText;
    private static Callback pendingCb;
    private static float rate = 0.9f;
    private static final HashMap<String, Callback> callbacks = new HashMap<>();
    private static int counter;

    public static void speak(final Activity activity, final String text, final float speechRate, final Callback cb) {
        rate = speechRate;
        activity.runOnUiThread(() -> {
            if (tts == null) {
                pendingText = text;
                pendingCb = cb;
                tts = new TextToSpeech(activity.getApplicationContext(), status -> {
                    if (status != TextToSpeech.SUCCESS) {
                        // no speech engine: try again next time, and tell Unity (it shows how to install one)
                        ready = false; tts = null;
                        Callback c = pendingCb; pendingCb = null; pendingText = null;
                        if (c != null) c.done("novoice");
                        return;
                    }
                                        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                        @Override public void onStart(String id) { }
                        @Override public void onDone(String id) { fire(id, "done"); }
                        @Override public void onError(String id) { fire(id, "error"); }
                        @Override public void onStop(String id, boolean interrupted) { fire(id, "stopped"); }
                    });
                    ready = true;
                    if (pendingText != null) { say(pendingText, pendingCb); pendingText = null; pendingCb = null; }
                });
            } else if (ready) {
                say(text, cb);
            } else {
                if (pendingCb != null && pendingCb != cb) pendingCb.done("stopped");   // replaced before the engine was ready
                pendingText = text;
                pendingCb = cb;
            }
        });
    }

    private static String spokenLang = "";

    private static void fire(String id, String what) {
        Callback c;
        synchronized (callbacks) { c = callbacks.remove(id); }
        if (c != null) c.done(what);
    }

    private static void say(String text, Callback cb) {
        // "\u0001ar\u0001text" = read in that language; plain text = German
        String lang = "de";
        if (text.length() > 2 && text.charAt(0) == 1) {
            int e = text.indexOf(1, 1);
            if (e > 1) { lang = text.substring(1, e); text = text.substring(e + 1); }
        }
        Locale loc = lang.equals("de") ? Locale.GERMANY : Locale.forLanguageTag(lang);
        if (tts.isLanguageAvailable(loc) < TextToSpeech.LANG_AVAILABLE) { if (cb != null) cb.done("novoice"); return; }
        if (!lang.equals(spokenLang)) { tts.setLanguage(loc); spokenLang = lang; }
        String id = "pa" + (++counter);
        if (cb != null) synchronized (callbacks) { callbacks.put(id, cb); }
        tts.setSpeechRate(rate);
        // the engine refuses very long texts: queue them in parts at sentence ends
        int max = Math.min(3500, TextToSpeech.getMaxSpeechInputLength() - 1);
        boolean first = true;
        while (text.length() > max) {
            int cut = text.lastIndexOf(". ", max);
            if (cut < max / 3) cut = max - 1;
            tts.speak(text.substring(0, cut + 1), first ? TextToSpeech.QUEUE_FLUSH : TextToSpeech.QUEUE_ADD, new Bundle(), id + "p");
            text = text.substring(cut + 1); first = false;
        }
        tts.speak(text, first ? TextToSpeech.QUEUE_FLUSH : TextToSpeech.QUEUE_ADD, new Bundle(), id);
    }

    public static void stop() {
        if (tts != null) tts.stop();
    }

    public static void openTtsSettings(Activity a) {
        try {
            android.content.Intent i = new android.content.Intent("com.android.settings.TTS_SETTINGS");
            i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
            a.startActivity(i);
        } catch (Throwable e) {
            try {
                android.content.Intent i = new android.content.Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA);
                i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                a.startActivity(i);
            } catch (Throwable ignored) { }
        }
    }

    public static void share(Activity a, String text) {
        android.content.Intent i = new android.content.Intent(android.content.Intent.ACTION_SEND);
        i.setType("text/plain");
        i.putExtra(android.content.Intent.EXTRA_TEXT, text);
        android.content.Intent c = android.content.Intent.createChooser(i, null);
        c.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
        a.startActivity(c);
    }

    public static boolean italianVoiceAvailable() {
        if (tts == null) return true;
        int r = tts.isLanguageAvailable(Locale.GERMANY);
        return r >= TextToSpeech.LANG_AVAILABLE;
    }
}

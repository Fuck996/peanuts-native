package dev.peanuts.i18n;

import android.widget.TextView;
import android.text.Spanned;
import android.text.SpannableStringBuilder;
import android.text.style.ReplacementSpan;
import dev.nxnative.android.R;

/** Display-only adapter. The exact original text stays available to code that routes by a row title. */
public final class DisplayZh {
    private DisplayZh() {}
    public static void set(TextView view, CharSequence source) {
        view.setTag(R.id.peanuts_source_text, source);
        view.setText(display(source));
    }
    /** Preserve the visual separator and translate the individual display labels in PUi.joined. */
    public static CharSequence display(CharSequence source) {
        if (!(source instanceof Spanned)) return L10n.tr(source);
        Spanned styled = (Spanned) source;
        ReplacementSpan[] spans = styled.getSpans(0, styled.length(), ReplacementSpan.class);
        java.util.List<Integer> separators = new java.util.ArrayList<>();
        for (ReplacementSpan span : spans) {
            if (span.getClass().getName().equals("dev.peanuts.ui.PUi$Bar")
                    && styled.getSpanEnd(span) == styled.getSpanStart(span) + 1)
                separators.add(styled.getSpanStart(span));
        }
        if (separators.isEmpty()) return source;
        java.util.Collections.sort(separators);
        SpannableStringBuilder out = new SpannableStringBuilder(source);
        int end = styled.length();
        for (int i = separators.size() - 1; i >= -1; --i) {
            int start = i < 0 ? 0 : separators.get(i) + 1;
            String part = styled.subSequence(start, end).toString();
            String translated = L10n.tr(part);
            if (!part.equals(translated)) out.replace(start, end, translated);
            end = start - 1;
        }
        return out;
    }
    public static CharSequence source(TextView view) {
        CharSequence shown = view.getText();
        Object raw = view.getTag(R.id.peanuts_source_text);
        if (raw instanceof CharSequence && android.text.TextUtils.equals(shown, display((CharSequence) raw))) {
            return (CharSequence) raw;
        }
        return shown;
    }
    public static String sourceString(TextView view) {
        return String.valueOf(source(view)).trim();
    }
}

package dev.peanuts.ui;

import android.app.Activity;
import android.text.Layout;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;

import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.TextView;

import dev.nxnative.android.BuildConfig;
import dev.nxnative.android.R;
import dev.peanuts.CommunityCompanions;

final class ModCreatorAbout {
    private ModCreatorAbout() {}

    static HorizontalScrollView tabStrip(Activity a) {
        HorizontalScrollView strip = new HorizontalScrollView(a);
        strip.setFillViewport(true);
        strip.setFocusable(false);
        return strip;
    }

    static void setTabs(HorizontalScrollView strip, PUi.Segmented tabs) {
        int minimumWidth = tabs.getPaddingLeft() + tabs.getPaddingRight();
        for (int i = 0; i < tabs.getChildCount(); i++) {
            TextView label = (TextView) tabs.getChildAt(i);
            int textWidth = (int) Math.ceil(Layout.getDesiredWidth(label.getText(), label.getPaint()));
            int naturalWidth = textWidth + label.getCompoundPaddingLeft() + label.getCompoundPaddingRight();
            label.setEllipsize(null);
            label.setLayoutParams(new LinearLayout.LayoutParams(naturalWidth, ViewGroup.LayoutParams.WRAP_CONTENT, 1));
            minimumWidth += naturalWidth;
        }
        tabs.setMinimumWidth(minimumWidth);
        strip.addView(tabs, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
    }

    static void focusBelow(HorizontalScrollView strip, View first) {
        ViewGroup tabs = (ViewGroup) strip.getChildAt(0);
        for (int i = 0; i < tabs.getChildCount(); i++) {
            tabs.getChildAt(i).setNextFocusDownId(first.getId());
        }
    }

    static String version() {
        String numeric = BuildConfig.VERSION_NAME;
        String[] numbers = numeric.split("\\.");
        if (numbers.length != 4) return numeric + " · 4NPC Mod";
        return numeric.substring(0, numeric.lastIndexOf('.')) + " · 4NPC Mod r" + numbers[3];
    }

    static void fill(Activity a, LinearLayout body) {
        LinearLayout creator = PUi.card(a);
        creator.addView(PUi.text(a, "4NPC", 26, R.color.bn_text, 800));
        PUi.add(creator, PUi.body(a, "Peanuts Native Chinese mod creator"), 6);
        PUi.add(creator, PUi.small(a, "GitHub @Fuck996"), 6);
        PUi.add(creator, PUi.body(a, "Project: SAN14 Companion"), 10);
        body.addView(creator, PUi.fill());

        AboutPage.Flow links = new AboutPage.Flow(a, PUi.dp(a, 8));
        links.addView(link(a, R.drawable.pn_creator_xiaohongshu, "Xiaohongshu", CommunityCompanions.XIAOHONGSHU));
        links.addView(link(a, R.drawable.pn_creator_bilibili, "Bilibili", CommunityCompanions.BILIBILI));
        links.addView(link(a, R.drawable.pn_creator_github, "GitHub", CommunityCompanions.REPOSITORY));
        links.addView(link(a, R.drawable.ic_wiki, "MIT License", CommunityCompanions.LICENSE));
        PUi.add(body, links, 14);
    }

    private static PUi.Action link(Activity a, int icon, String label, String url) {
        return new PUi.Action(a, icon, label, PUi.Kind.TONAL, v -> AboutPage.open(a, url));
    }
}

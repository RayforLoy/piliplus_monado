package com.example.piliplus.vr;

import android.content.Context;

import io.github.gblandro.p5m.XrBridge;

/** Shares the same heading-follow preference between the browser and cinema. */
final class Cv10HeadFollow {
    private static final String PREFS = "pili_vr";
    private static final String KEY = "head_follow_enabled";

    private Cv10HeadFollow() {}

    static boolean isEnabled(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY, false);
    }

    static void setEnabled(Context context, XrBridge xr, boolean enabled) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(KEY, enabled).apply();
        apply(xr, enabled);
    }

    static void apply(XrBridge xr, boolean enabled) {
        if (xr != null) nativeSetEnabled(xr.getNativeHandle(), enabled);
    }

    private static native void nativeSetEnabled(long session, boolean enabled);
}

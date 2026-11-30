package com.example.piliplus.vr;

import android.content.Context;
import android.hardware.display.DeviceProductInfo;
import android.hardware.display.DisplayManager;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbManager;
import android.os.Build;
import android.view.Display;

/** Finds the CV10 output before the player starts OpenXR. */
final class Cv10Headset {
    private static final String DISPLAY_NAME = "HUAWEIAV03";

    private Cv10Headset() {}

    static Display findDisplay(Context context) {
        DisplayManager displays = context.getSystemService(DisplayManager.class);
        if (displays == null) return null;

        Display fallback = null;
        boolean ambiguous = false;
        for (Display display : displays.getDisplays(DisplayManager.DISPLAY_CATEGORY_PRESENTATION)) {
            if (!display.isValid() || display.getDisplayId() == Display.DEFAULT_DISPLAY) continue;
            if (isNamedCv10(display.getName())) return display;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                DeviceProductInfo info = display.getDeviceProductInfo();
                if (info != null && isNamedCv10(info.getName())) return display;
            }
            if (hasPanelMode(display)) {
                ambiguous |= fallback != null;
                fallback = display;
            }
        }

        // Some phones use a generic display label. Require matching USB hardware for the mode fallback.
        return fallback != null && !ambiguous && hasCv10Usb(context) ? fallback : null;
    }

    private static boolean isNamedCv10(String name) {
        return name != null && DISPLAY_NAME.equalsIgnoreCase(name.trim());
    }

    private static boolean hasPanelMode(Display display) {
        for (Display.Mode mode : display.getSupportedModes()) {
            if (mode.getPhysicalWidth() == 3200 && mode.getPhysicalHeight() == 1600) return true;
        }
        return false;
    }

    private static boolean hasCv10Usb(Context context) {
        UsbManager usb = context.getSystemService(UsbManager.class);
        if (usb == null) return false;
        for (UsbDevice device : usb.getDeviceList().values()) {
            int product = device.getProductId();
            if (device.getVendorId() == 0x12d1 && (product == 0x107e || product == 0x1092)) return true;
        }
        return false;
    }
}

// HelpNet1Frame.cpp
#include "configuration.h"

#if HAS_SCREEN

#include "OLEDDisplay.h"
#include "OLEDDisplayUi.h"
#include "HelpNet1Frame.h"
#include "graphics/ScreenFonts.h"
#include "graphics/SharedUIDisplay.h"

namespace graphics {

namespace HelpNet1Frame {

void drawHelpNet1Frame(OLEDDisplay *display, OLEDDisplayUiState *state, int16_t x, int16_t y) {
    // Optional: remove clear() if Meshtastic already clears the frame buffer
    // display->clear();

    display->setFont(FONT_MEDIUM);
    display->setTextAlignment(TEXT_ALIGN_CENTER);
    display->drawString(64 + x, 10 + y, "HELPNET1");

    display->drawLine(0 + x, 25 + y, 128 + x, 25 + y);

    display->setFont(FONT_SMALL);
    display->setTextAlignment(TEXT_ALIGN_LEFT);

    const char* menuItems[] = {
        "-> Send Messages",
        "-> WiFi On/Off",
        "-> Battery Level",
        "-> Received Messages",
        "-> My Location"
    };

    int startY = 32 + y;
    int lineHeight = 11;

    for (int i = 0; i < 5; i++) {
        int yPos = startY + (i * lineHeight);
        display->drawString(4 + x, yPos, menuItems[i]);
    }
}

} // namespace HelpNet1Frame

} // namespace graphics

#endif

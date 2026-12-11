#include "configuration.h"
#if HAS_SCREEN
#include "Helpnet1LogoScreen.h"
#include "graphics/ScreenFonts.h"

namespace graphics
{

namespace Helpnet1Logo
{

void drawHelpnet1LogoFrame(OLEDDisplay *display, OLEDDisplayUiState *state, int16_t x, int16_t y)
{
    display->clear();
    display->setTextAlignment(TEXT_ALIGN_CENTER);
    display->setColor(OLEDDISPLAY_COLOR::WHITE);

    // Draw a simple boxed H instead of the stock Meshtastic logo.
    display->drawRect(18 + x, 10 + y, 28, 28);
    display->fillRect(24 + x, 15 + y, 4, 18);
    display->fillRect(36 + x, 15 + y, 4, 18);
    display->fillRect(24 + x, 21 + y, 16, 4);

    display->setFont(FONT_MEDIUM);
    display->drawString(82 + x, 16 + y, "Helpnet1");

    display->setFont(FONT_SMALL);
    display->drawString(82 + x, 30 + y, "Emergency Mesh");

    display->drawLine(14 + x, 44 + y, 114 + x, 44 + y);
    display->drawString(64 + x, 53 + y, "Resilient local comms");
}

} // namespace Helpnet1Logo

} // namespace graphics

#endif // HAS_SCREEN

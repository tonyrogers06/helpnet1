#pragma once

#include <OLEDDisplay.h>
#include <OLEDDisplayUi.h>

namespace graphics
{

namespace Helpnet1Logo
{

// Frame callback function for HelpNet1 boot/logo screen
void drawHelpnet1LogoFrame(OLEDDisplay *display, OLEDDisplayUiState *state, int16_t x, int16_t y);

} // namespace Helpnet1Logo

} // namespace graphics
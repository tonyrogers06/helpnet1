// HelpNet1Frame.h
#pragma once

#include "OLEDDisplay.h"
#include "OLEDDisplayUi.h"

namespace graphics {

namespace HelpNet1Frame {

// Frame callback function for HelpNet1 home screen
void drawHelpNet1Frame(OLEDDisplay *display, OLEDDisplayUiState *state, int16_t x, int16_t y);

} // namespace HelpNet1Frame

} // namespace graphics

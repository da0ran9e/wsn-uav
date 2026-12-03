# wsn-energy module: energy of the ground network over its whole life (paper/j1/ENERGY-MODEL-vi.md, chatlog 451-452).
# Battery and device-part energy models on the ns-3 energy API (the radio's state from the lr-wpan PHY's trace source),
# a TSCH-like scheduled MAC that drives the lr-wpan PHY, the forest ground-to-ground channel, and a spectrum channel that
# only reaches the PHYs listening on the signal's channel. No ns-3 class is changed (CLAUDE.md section 6).

build_lib(
  LIBNAME wsn-energy

  SOURCE_FILES
    model/forest-g2g-loss.cc
    model/on-list-spectrum-channel.cc
    model/radio-energy-model.cc
    model/component-energy-model.cc
    model/slot-mac.cc

  HEADER_FILES
    model/forest-g2g-loss.h
    model/on-list-spectrum-channel.h
    model/radio-energy-model.h
    model/component-energy-model.h
    model/slot-mac.h

  LIBRARIES_TO_LINK
    ${liblr-wpan}
    ${libenergy}
    ${libspectrum}
    ${libpropagation}
    ${libmobility}
    ${libnetwork}
    ${libcore}
)

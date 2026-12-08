# wsn-p0 module: the phase-0 algorithms of J1 run in ns-3 packet by packet (paper/j1/SIM-PLAN-vi.md section 10, chatlog
# 496-497). The algorithms are C++ ports of paper/j1/analysis/p0_*.py, checked byte by byte against them; the protocols run
# as ns-3 applications over the lr-wpan PHY and MAC (CSMA/CA) and the forest channel of wsn-energy. No ns-3 class is changed
# (CLAUDE.md section 6).

build_lib(
  LIBNAME wsn-p0

  SOURCE_FILES
    model/p0-util.cc
    model/p0-cells-logic.cc
    model/neighbour-spectrum-channel.cc
    model/p0-cells-app.cc
    model/p0-ch-logic.cc
    model/p0-ch-app.cc

  HEADER_FILES
    model/p0-util.h
    model/p0-cells-logic.h
    model/neighbour-spectrum-channel.h
    model/p0-cells-app.h
    model/p0-ch-logic.h
    model/p0-ch-app.h

  LIBRARIES_TO_LINK
    ${libwsn-energy}
    ${liblr-wpan}
    ${libspectrum}
    ${libpropagation}
    ${libmobility}
    ${libnetwork}
    ${libcore}
)

# The ports must round as numpy does: no fused multiply-add unless written (-march=native turns FMA on).
target_compile_options(wsn-p0 PRIVATE -ffp-contract=off)

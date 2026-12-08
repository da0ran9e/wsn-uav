# wsn-p0 examples.

# Check of the C++ cell-building steps 2-6 against p0_cells.py on its dumped beacon counts (no packets).
build_lib_example(
  NAME p0-cells-check
  SOURCE_FILES p0-cells-check.cc
  LIBRARIES_TO_LINK
    ${libwsn-p0}
    ${libcore}
)

# Check of the distributed CH choice against p0_ch.py, every message delivered by the next round (no packets).
build_lib_example(
  NAME p0-ch-check
  SOURCE_FILES p0-ch-check.cc
  LIBRARIES_TO_LINK
    ${libwsn-p0}
    ${libcore}
)

# Phase 0 on a forest map in ns-3, packet by packet.
build_lib_example(
  NAME p0-run
  SOURCE_FILES p0-run.cc
  LIBRARIES_TO_LINK
    ${libwsn-p0}
    ${libwsn-energy}
    ${liblr-wpan}
    ${libspectrum}
    ${libpropagation}
    ${libmobility}
    ${libnetwork}
    ${libcore}
)

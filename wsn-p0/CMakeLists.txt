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
    model/p0-ai-logic.cc
    model/p0-axis-logic.cc
    model/p0-table.cc
    model/p0-mesh.cc
    model/p0-lora.cc
    model/p0-up.cc
    model/p0-trace.cc

  HEADER_FILES
    model/p0-util.h
    model/p0-cells-logic.h
    model/neighbour-spectrum-channel.h
    model/p0-cells-app.h
    model/p0-ch-logic.h
    model/p0-ch-app.h
    model/p0-json.h
    model/p0-ai-logic.h
    model/p0-axis-logic.h
    model/p0-table.h
    model/p0-mesh.h
    model/p0-lora.h
    model/p0-up.h
    model/p0-trace.h

  LIBRARIES_TO_LINK
    ${liblorawan}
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

# HiGHS 1.12.0, the MILP solver of scipy 1.17.1 (tools/ns3-setup.sh builds it into HIGHS_ROOT).
if(NOT DEFINED HIGHS_ROOT)
  set(HIGHS_ROOT /home/user/highs)
endif()
target_include_directories(wsn-p0 PRIVATE ${HIGHS_ROOT}/include/highs)
target_link_libraries(wsn-p0 PUBLIC ${HIGHS_ROOT}/lib/libhighs.so)
set_target_properties(wsn-p0 PROPERTIES BUILD_RPATH ${HIGHS_ROOT}/lib INSTALL_RPATH ${HIGHS_ROOT}/lib)

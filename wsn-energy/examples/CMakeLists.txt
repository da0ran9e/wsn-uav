# wsn-energy examples.

# Background operation of a whole forest map on the scheduled MAC: every device's energy by part over a simulated period.
build_lib_example(
  NAME wsn-energy-bg
  SOURCE_FILES energy-bg.cc
  LIBRARIES_TO_LINK
    ${libwsn-energy}
    ${liblr-wpan}
    ${libenergy}
    ${libspectrum}
    ${libpropagation}
    ${libmobility}
    ${libnetwork}
    ${libcore}
)

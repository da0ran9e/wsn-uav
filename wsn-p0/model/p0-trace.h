#ifndef WSN_P0_TRACE_H
#define WSN_P0_TRACE_H

// One CSV row per event of a p0-run (chatlog 502), for figures, charts and debugging:
//   t,stage,event,node,peer,kind,id,bytes,info
// t: simulated seconds; stage: cells, ch, mesh, lora, up, bs; event: what happened (tx, rx, mac_ok, mac_fail, false_ack,
// deliver, drop, decide, round, emit, e2e_ack_tx, e2e_acked, e2e_retx, e2e_give_up, timeout, series, ...); node: the node
// it happened at (-1 the BS); peer: the other node (the receiver of a frame, the sender of a reception); kind: frame or
// message type; id: sequence number, round or record; bytes: frame or message size; info: key=value pairs separated by
// spaces (commas are replaced). Empty fields mean "not applicable". Off unless Open() was called; broadcast receptions
// of cell building (several million rows) only with rx = true. A path ending in .gz is written through gzip.

#include <climits>
#include <cstdint>
#include <cstdio>
#include <string>

namespace ns3
{
namespace wsnp0
{

class Trace
{
  public:
    static const int NA = INT_MIN;  ///< an empty field

    static void Open(const std::string& path, bool rx);
    static void Close();

    static bool On()
    {
        return s_f != nullptr;
    }

    /** Also every broadcast reception of cell building. */
    static bool Rx()
    {
        return s_f != nullptr && s_rx;
    }

    static void Row(const char* stage,
                    const char* event,
                    int node,
                    int peer,
                    const std::string& kind,
                    int64_t id,
                    int bytes,
                    const std::string& info = "");

  private:
    static FILE* s_f;
    static bool s_rx;
    static bool s_pipe;
};

} // namespace wsnp0
} // namespace ns3

#endif

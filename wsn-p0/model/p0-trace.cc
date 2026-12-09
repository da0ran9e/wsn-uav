#include "p0-trace.h"

#include "ns3/abort.h"
#include "ns3/simulator.h"

namespace ns3
{
namespace wsnp0
{

FILE* Trace::s_f = nullptr;
bool Trace::s_rx = false;
bool Trace::s_pipe = false;

void
Trace::Open(const std::string& path, bool rx)
{
    Close();
    s_pipe = path.size() > 3 && path.compare(path.size() - 3, 3, ".gz") == 0;
    s_f = s_pipe ? popen(("gzip -c > '" + path + "'").c_str(), "w") : std::fopen(path.c_str(), "w");
    NS_ABORT_MSG_IF(!s_f, "cannot write the trace " << path);
    std::setvbuf(s_f, nullptr, _IOFBF, 1 << 20);
    s_rx = rx;
    std::fputs("t,stage,event,node,peer,kind,id,bytes,info\n", s_f);
}

void
Trace::Close()
{
    if (!s_f)
    {
        return;
    }
    if (s_pipe)
    {
        pclose(s_f);
    }
    else
    {
        std::fclose(s_f);
    }
    s_f = nullptr;
}

void
Trace::Row(const char* stage,
           const char* event,
           int node,
           int peer,
           const std::string& kind,
           int64_t id,
           int bytes,
           const std::string& info)
{
    if (!s_f)
    {
        return;
    }
    char head[96];
    std::snprintf(head, sizeof head, "%.6f,%s,%s,", Simulator::Now().GetSeconds(), stage, event);
    std::string row = head;
    auto num = [&row](int64_t v, bool na) {
        if (!na)
        {
            row += std::to_string(v);
        }
        row += ',';
    };
    num(node, node == NA);
    num(peer, peer == NA);
    row += kind;
    row += ',';
    num(id, id == NA);
    num(bytes, bytes == NA);
    for (char c : info)
    {
        row += c == ',' ? ';' : c;
    }
    row += '\n';
    std::fputs(row.c_str(), s_f);
}

} // namespace wsnp0
} // namespace ns3

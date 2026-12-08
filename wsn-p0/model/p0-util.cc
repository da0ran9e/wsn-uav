#include "p0-util.h"

#include <cmath>
#include <map>
#include <stdexcept>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <limits>

namespace p0
{

const int NB[6][2] = {{1, 0}, {0, 1}, {-1, 1}, {-1, 0}, {0, -1}, {1, -1}};

Hex
CellOf(double x, double y, double R)
{
    double q = (std::sqrt(3.0) / 3 * x - y / 3) / R;
    double r = (2.0 / 3 * y) / R;
    double s = -q - r;
    // Python's round(): half to even
    double rq = std::nearbyint(q);
    double rr = std::nearbyint(r);
    double rs = std::nearbyint(s);
    double dq = std::fabs(rq - q);
    double dr = std::fabs(rr - r);
    double ds = std::fabs(rs - s);
    if (dq > dr && dq > ds)
    {
        rq = -rr - rs;
    }
    else if (dr > ds)
    {
        rr = -rq - rs;
    }
    return Hex{static_cast<int>(rq), static_cast<int>(rr)};
}

void
Centre(const Hex& h, double R, double& x, double& y)
{
    x = std::sqrt(3.0) * R * (h.q + h.r / 2.0);
    y = 1.5 * R * h.r;
}

std::vector<Hex>
Nbrs(const Hex& h)
{
    std::vector<Hex> out;
    for (const auto& d : NB)
    {
        out.push_back(Hex{h.q + d[0], h.r + d[1]});
    }
    return out;
}

bool
Adjacent(const Hex& h, const Hex& g)
{
    for (const auto& d : NB)
    {
        if (g.q - h.q == d[0] && g.r - h.r == d[1])
        {
            return true;
        }
    }
    return false;
}

double
NpSum(const double* a, size_t n)
{
    if (n < 8)
    {
        double res = 0.0;
        for (size_t i = 0; i < n; ++i)
        {
            res += a[i];
        }
        return res;
    }
    if (n <= 128)
    {
        double r[8];
        for (int j = 0; j < 8; ++j)
        {
            r[j] = a[j];
        }
        size_t i = 8;
        for (; i < n - (n % 8); i += 8)
        {
            for (int j = 0; j < 8; ++j)
            {
                r[j] += a[i + j];
            }
        }
        double res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
        for (; i < n; ++i)
        {
            res += a[i];
        }
        return res;
    }
    size_t n2 = n / 2;
    n2 -= n2 % 8;
    return NpSum(a, n2) + NpSum(a + n2, n - n2);
}

double
NpSum(const std::vector<double>& a)
{
    return NpSum(a.data(), a.size());
}

std::string
PyRepr(double x)
{
    if (std::isnan(x))
    {
        return "nan";
    }
    if (std::isinf(x))
    {
        return x > 0 ? "inf" : "-inf";
    }
    if (x == 0)
    {
        return std::signbit(x) ? "-0.0" : "0.0";
    }
    char buf[64];
    int p = 1;
    for (; p <= 17; ++p)
    {
        std::snprintf(buf, sizeof buf, "%.*e", p - 1, x);
        if (std::strtod(buf, nullptr) == x)
        {
            break;
        }
    }
    // buf: [-]d[.ddd]e(+|-)xx
    std::string s(buf);
    bool neg = s[0] == '-';
    if (neg)
    {
        s = s.substr(1);
    }
    size_t epos = s.find('e');
    int e = std::atoi(s.c_str() + epos + 1);
    std::string digits;
    for (size_t i = 0; i < epos; ++i)
    {
        if (s[i] != '.')
        {
            digits += s[i];
        }
    }
    while (digits.size() > 1 && digits.back() == '0')
    {
        digits.pop_back();
    }
    std::string out;
    if (e >= -4 && e < 16)
    {
        if (e >= 0)
        {
            std::string ip = digits.substr(0, std::min<size_t>(digits.size(), e + 1));
            while (ip.size() < static_cast<size_t>(e + 1))
            {
                ip += '0';
            }
            std::string fp = digits.size() > static_cast<size_t>(e + 1) ? digits.substr(e + 1) : "0";
            out = ip + "." + fp;
        }
        else
        {
            out = "0." + std::string(-e - 1, '0') + digits;
        }
    }
    else
    {
        out = digits.substr(0, 1);
        if (digits.size() > 1)
        {
            out += "." + digits.substr(1);
        }
        char eb[16];
        std::snprintf(eb, sizeof eb, "e%c%02d", e < 0 ? '-' : '+', std::abs(e));
        out += eb;
    }
    return neg ? "-" + out : out;
}

double
Round(double x, int nd)
{
    if (!std::isfinite(x))
    {
        return x;
    }
    char buf[64];
    std::snprintf(buf, sizeof buf, "%.*f", nd, x);
    return std::strtod(buf, nullptr);
}

std::string
PyRound(double x, int nd)
{
    return PyRepr(Round(x, nd));
}

double
PyDist(double x1, double y1, double x2, double y2)
{
    double v[2] = {std::fabs(x1 - x2), std::fabs(y1 - y2)};
    double mx = std::max(v[0], v[1]);
    if (mx == 0 || std::isinf(mx))
    {
        return mx;
    }
    int e;
    std::frexp(mx, &e);
    double scale = std::ldexp(1.0, -e);
    double csum = 1.0, f1 = 0.0, f2 = 0.0;
    auto fastSum = [](double a, double b, double& lo) {
        double x = a + b;
        double z = x - a;
        lo = b - z;
        return x;
    };
    for (double vi : v)
    {
        double x = vi * scale;
        double hi = x * x;
        double lo = std::fma(x, x, -hi);
        double slo;
        csum = fastSum(csum, hi, slo);
        f1 += lo;
        f2 += slo;
    }
    double h = std::sqrt(csum - 1.0 + (f1 + f2));
    double hi = -h * h;
    double lo = std::fma(-h, h, -hi);
    double slo;
    csum = fastSum(csum, hi, slo);
    f1 += lo;
    f2 += slo;
    double x = csum - 1.0 + (f1 + f2);
    h += x / (2.0 * h);
    return h / scale;
}

std::string
Fmt(const char* fmt, ...)
{
    char buf[512];
    va_list ap;
    va_start(ap, fmt);
    std::vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    return buf;
}

uint64_t
Mix(uint64_t x)
{
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

namespace
{
double
Unit(uint64_t h)
{
    return ((h >> 11) + 0.5) * 0x1.0p-53;
}
} // namespace

double
ShadowDb(uint64_t seed, uint32_t a, uint32_t b, double sigma)
{
    uint64_t lo = std::min(a, b);
    uint64_t hi = std::max(a, b);
    uint64_t h = Mix(Mix(Mix(seed) ^ ((lo << 32) | hi)) ^ 1ULL);
    return sigma * std::sqrt(-2 * std::log(Unit(h))) * std::cos(2 * M_PI * Unit(Mix(h)));
}

double
LinkRange(double pl0, double n, double p, double ptx)
{
    const double sens = -100.0;
    return std::pow(10.0, (ptx - (sens - 10 * std::log10(std::log(1 / p))) - pl0) / (10 * n));
}

double
Prr(const Channel& ch, double d, double shadowDb)
{
    double prx = ch.ptx - (ch.pl0 + 10 * ch.n * std::log10(std::max(d, 1.0))) - shadowDb;
    return std::exp(-std::pow(10.0, (ch.sens - prx) / 10));
}

void
Prior(const Channel& ch, double d, double most, double& m, double& w0)
{
    static const double HZ[16] = {-6.630878198393129,  -5.472225705949343,  -4.492955302520011,  -3.6008736241715487,
                                  -2.7602450476307014, -1.9519803457163334, -1.1638291005549648, -0.3867606045005574,
                                  0.3867606045005574,  1.1638291005549648,  1.9519803457163334,  2.7602450476307014,
                                  3.6008736241715487,  4.492955302520011,   5.472225705949343,   6.630878198393129};
    static const double HW[16] = {1.4978147231618412e-10, 1.309473216286817e-07, 1.530003216248732e-05,
                                  0.0005259849265739087,  0.007266937601184749,  0.04728475235401406,
                                  0.1583383727509497,     0.286568521238012,     0.286568521238012,
                                  0.1583383727509497,     0.04728475235401406,   0.007266937601184749,
                                  0.0005259849265739087,  1.530003216248732e-05, 1.309473216286817e-07,
                                  1.4978147231618412e-10};
    double prx = ch.ptx - (ch.pl0 + 10 * ch.n * std::log10(std::max(d, 1.0)));
    double p[16];
    double pp[16];
    for (int k = 0; k < 16; ++k)
    {
        p[k] = std::exp(-std::pow(10.0, (ch.sens - prx + ch.sigma * HZ[k]) / 10));
        pp[k] = p[k] * p[k];
    }
    double s1 = 0;
    double s2 = 0;
    for (int k = 0; k < 16; ++k)
    {
        s1 += p[k] * HW[k];
        s2 += pp[k] * HW[k];
    }
    m = s1;
    double v = s2 - m * m;
    double n0 = v > 1e-12 ? m * (1 - m) / std::max(v, 1e-12) - 1 : std::numeric_limits<double>::infinity();
    w0 = std::min(std::max(n0, 0.0), most);
}

int64_t
PySet::HashInt(int64_t v)
{
    return v == -1 ? -2 : v;  // small ints hash to themselves
}

int64_t
PySet::HashHex(const Hex& h)
{
    // tuplehash of CPython 3.8+ (xxHash-like lanes)
    const uint64_t P1 = 11400714785074694791ULL, P2 = 14029467366897019727ULL, P5 = 2870177450012600261ULL;
    uint64_t acc = P5;
    for (int64_t item : {static_cast<int64_t>(h.q), static_cast<int64_t>(h.r)})
    {
        uint64_t lane = static_cast<uint64_t>(HashInt(item));
        acc += lane * P2;
        acc = (acc << 31) | (acc >> 33);
        acc *= P1;
    }
    acc += 2ULL ^ (P5 ^ 3527539ULL);
    if (acc == static_cast<uint64_t>(-1))
    {
        return 1546275796;
    }
    return static_cast<int64_t>(acc);
}

int64_t
PySet::KeyHex(const Hex& h)
{
    return (static_cast<int64_t>(h.q) << 32) ^ static_cast<uint32_t>(h.r);
}

Hex
PySet::HexKey(int64_t k)
{
    return Hex{static_cast<int>(k >> 32), static_cast<int>(static_cast<int32_t>(k & 0xffffffff))};
}

void
PySet::InsertClean(std::vector<Entry>& t, size_t mask, int64_t key, int64_t hash)
{
    size_t perturb = static_cast<size_t>(hash);
    size_t i = static_cast<size_t>(hash) & mask;
    while (true)
    {
        if (t[i].st == EMPTY)
        {
            t[i] = Entry{ACTIVE, key, hash};
            return;
        }
        if (i + 9 <= mask)
        {
            for (size_t j = 1; j <= 9; ++j)
            {
                if (t[i + j].st == EMPTY)
                {
                    t[i + j] = Entry{ACTIVE, key, hash};
                    return;
                }
            }
        }
        perturb >>= 5;
        i = (i * 5 + 1 + perturb) & mask;
    }
}

void
PySet::Resize(size_t minused)
{
    size_t newsize = 8;
    while (newsize <= minused)
    {
        newsize <<= 1;
    }
    std::vector<Entry> nt(newsize);
    for (const auto& e : m_t)
    {
        if (e.st == ACTIVE)
        {
            InsertClean(nt, newsize - 1, e.key, e.hash);
        }
    }
    m_t.swap(nt);
    m_mask = newsize - 1;
    m_fill = m_used;
}

void
PySet::Add(int64_t key, int64_t hash)
{
    size_t mask = m_mask;
    size_t i = static_cast<size_t>(hash) & mask;
    size_t perturb = static_cast<size_t>(hash);
    long freeslot = -1;
    while (true)
    {
        size_t probes = (i + 9 <= mask) ? 9 : 0;
        size_t k = i;
        while (true)
        {
            Entry& e = m_t[k];
            if (e.st == EMPTY)
            {
                if (freeslot >= 0)
                {
                    m_t[freeslot] = Entry{ACTIVE, key, hash};
                    ++m_used;
                    return;
                }
                e = Entry{ACTIVE, key, hash};
                ++m_fill;
                ++m_used;
                if (m_fill * 5 >= mask * 3)
                {
                    Resize(m_used > 50000 ? m_used * 2 : m_used * 4);
                }
                return;
            }
            if (e.st == ACTIVE && e.hash == hash && e.key == key)
            {
                return;
            }
            if (e.st == DUMMY)
            {
                freeslot = static_cast<long>(k);  // CPython 3.11 keeps the last dummy of the probe path
            }
            if (probes == 0)
            {
                break;
            }
            --probes;
            ++k;
        }
        perturb >>= 5;
        i = (i * 5 + 1 + perturb) & mask;
    }
}

size_t
PySet::Lookup(int64_t key, int64_t hash) const
{
    size_t mask = m_mask;
    size_t i = static_cast<size_t>(hash) & mask;
    size_t perturb = static_cast<size_t>(hash);
    while (true)
    {
        size_t probes = (i + 9 <= mask) ? 9 : 0;
        size_t k = i;
        while (true)
        {
            const Entry& e = m_t[k];
            if (e.st == EMPTY || (e.st == ACTIVE && e.hash == hash && e.key == key))
            {
                return k;
            }
            if (probes == 0)
            {
                break;
            }
            --probes;
            ++k;
        }
        perturb >>= 5;
        i = (i * 5 + 1 + perturb) & mask;
    }
}

bool
PySet::Discard(int64_t key, int64_t hash)
{
    size_t k = Lookup(key, hash);
    if (m_t[k].st != ACTIVE)
    {
        return false;
    }
    m_t[k].st = DUMMY;
    m_t[k].hash = -1;
    --m_used;
    return true;
}

bool
PySet::Contains(int64_t key, int64_t hash) const
{
    return m_t[Lookup(key, hash)].st == ACTIVE;
}

int64_t
PySet::Pop()
{
    if (m_used == 0)
    {
        throw std::runtime_error("pop from an empty set");
    }
    size_t i = m_finger & m_mask;
    while (m_t[i].st != ACTIVE)
    {
        ++i;
        if (i > m_mask)
        {
            i = 0;
        }
    }
    int64_t key = m_t[i].key;
    m_t[i].st = DUMMY;
    m_t[i].hash = -1;
    --m_used;
    m_finger = i + 1;
    return key;
}

void
PySet::Merge(const PySet& o)
{
    if (o.m_used == 0 || &o == this)
    {
        return;
    }
    if ((m_fill + o.m_used) * 5 >= m_mask * 3)
    {
        Resize((m_used + o.m_used) * 2);
    }
    if (m_fill == 0 && m_mask == o.m_mask && o.m_fill == o.m_used)
    {
        m_t = o.m_t;
        m_fill = o.m_fill;
        m_used = o.m_used;
        return;
    }
    if (m_fill == 0)
    {
        m_fill = o.m_used;
        m_used = o.m_used;
        for (const auto& e : o.m_t)
        {
            if (e.st == ACTIVE)
            {
                InsertClean(m_t, m_mask, e.key, e.hash);
            }
        }
        return;
    }
    for (const auto& e : o.m_t)
    {
        if (e.st == ACTIVE)
        {
            Add(e.key, e.hash);
        }
    }
}

std::vector<int64_t>
PySet::Keys() const
{
    std::vector<int64_t> out;
    for (const auto& e : m_t)
    {
        if (e.st == ACTIVE)
        {
            out.push_back(e.key);
        }
    }
    return out;
}

std::vector<Hex>
PySet::Hexes() const
{
    std::vector<Hex> out;
    for (int64_t k : Keys())
    {
        out.push_back(HexKey(k));
    }
    return out;
}

std::vector<int>
PySet::Ints() const
{
    std::vector<int> out;
    for (int64_t k : Keys())
    {
        out.push_back(static_cast<int>(k));
    }
    return out;
}

std::vector<int>
PySetOrder(const std::vector<int>& seq)
{
    PySet s;
    for (int v : seq)
    {
        s.Add(v, PySet::HashInt(v));
    }
    std::vector<int> out;
    for (int64_t k : s.Keys())
    {
        out.push_back(static_cast<int>(k));
    }
    return out;
}

std::vector<Hex>
PySetOrder(const std::vector<Hex>& seq)
{
    PySet s;
    for (const Hex& h : seq)
    {
        s.AddHex(h);
    }
    return s.Hexes();
}

std::vector<int>
PySetUnionOrder(const std::vector<int>& a, const std::vector<int>& b)
{
    PySet sa, sb, r;
    for (int v : a)
    {
        sa.Add(v, PySet::HashInt(v));
    }
    for (int v : b)
    {
        sb.Add(v, PySet::HashInt(v));
    }
    r.Merge(sa);  // set_copy: a new set updated from a
    r.Merge(sb);
    std::vector<int> out;
    for (int64_t k : r.Keys())
    {
        out.push_back(static_cast<int>(k));
    }
    return out;
}

std::vector<std::string>
SplitCsv(const std::string& line)
{
    std::vector<std::string> out;
    std::string cur;
    for (char c : line)
    {
        if (c == ',')
        {
            out.push_back(cur);
            cur.clear();
        }
        else if (c != '\r' && c != '\n')
        {
            cur += c;
        }
    }
    out.push_back(cur);
    return out;
}

} // namespace p0

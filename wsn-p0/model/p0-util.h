#ifndef WSN_P0_UTIL_H
#define WSN_P0_UTIL_H

// Helpers shared by the phase-0 algorithms (paper/j1/SIM-PLAN-vi.md section 10, chatlog 496-497): the hexagonal cells, the
// forest channel numbers, and the numerics the Python versions use (numpy's pairwise sum, Python's float repr and round), so
// that the C++ ports write the same bytes as the Python scripts on the same inputs. No ns-3 header: the algorithms build and
// are checked on their own as well as inside the ns-3 module.

#include <cstdint>
#include <string>
#include <vector>

namespace p0
{

/** A cell of the pointy-top axial lattice; ordered as Python tuples (q, r). */
struct Hex
{
    int q{0};
    int r{0};

    bool operator<(const Hex& o) const
    {
        return q < o.q || (q == o.q && r < o.r);
    }

    bool operator==(const Hex& o) const
    {
        return q == o.q && r == o.r;
    }

    bool operator!=(const Hex& o) const
    {
        return !(*this == o);
    }
};

/** The six neighbour offsets in turning order (p0_cells.NB). */
extern const int NB[6][2];

/** The cell of a point (p0_cells.cell_of). */
Hex CellOf(double x, double y, double R);
/** Centre of a cell (p0_ch.centre). */
void Centre(const Hex& h, double R, double& x, double& y);
/** The six neighbours of a cell in NB order. */
std::vector<Hex> Nbrs(const Hex& h);
/** True if g is one of the six neighbours of h. */
bool Adjacent(const Hex& h, const Hex& g);

/** numpy's pairwise sum of a contiguous float64 vector (np.sum, ndarray.sum(axis=-1), np.mean before the division). */
double NpSum(const double* a, size_t n);
double NpSum(const std::vector<double>& a);

/** Python's repr of a float (shortest round trip, fixed notation for exponents in [-4, 16)). */
std::string PyRepr(double x);
/** repr(round(x, nd)). */
std::string PyRound(double x, int nd);
/** round(x, nd) as a double. */
double Round(double x, int nd);
/** Python's math.dist of two points (CPython 3.11 vector_norm: scaled, compensated sum of squares, one correction). */
double PyDist(double x1, double y1, double x2, double y2);
/** printf into a string. */
std::string Fmt(const char* fmt, ...);

/** splitmix64, as ForestG2gLoss and p0_tsch.mix. */
uint64_t Mix(uint64_t x);
/** Static shadowing of a node pair, dB: the draw of ForestG2gLoss (wsn-energy) for the same seed (p0_tsch.shadow_db). */
double ShadowDb(uint64_t seed, uint32_t a, uint32_t b, double sigma);

/** Channel of a forest map (map.json "channel") and the radio of the parameters (energy_params.yaml radio). */
struct Channel
{
    double pl0{47.31};
    double n{2.6126};
    double sigma{4.4};
    double ptx{10.0};
    double sens{-100.0};
};

/** Distance at which one frame gets through with probability p under Rayleigh fading at the mean path loss
 * (uav-l2/tools/g2g_forest.link_range, with its fixed +10 dBm and -100 dBm). */
double LinkRange(double pl0, double n, double p = 0.9, double ptx = 10.0);
/** Delivery probability of a frame under Rayleigh fading (p0_tsch.link_prr); shadowDb is subtracted from the mean power. */
double Prr(const Channel& ch, double d, double shadowDb);
/** What the channel model says of a link of length d before any beacon (p0_cells.prior): mean delivery over the static
 * shadowing and the weight of a Beta prior with that mean and the shadowing's spread, at most `most`. */
void Prior(const Channel& ch, double d, double most, double& m, double& w0);

/**
 * A model of CPython 3.11's set (setobject.c), for the iteration order of the sets the Python versions iterate: the table,
 * linear probes then perturbation, the resize policy, set_merge. Keys are ints or (q, r) tuples, hashed as CPython does.
 */
class PySet
{
  public:
    static int64_t HashInt(int64_t v);
    static int64_t HashHex(const Hex& h);
    /** The key a (q, r) tuple is stored under. */
    static int64_t KeyHex(const Hex& h);
    static Hex HexKey(int64_t k);

    /** set.add (set_add_entry of 3.11: reuses the last dummy slot on the probe path) */
    void Add(int64_t key, int64_t hash);
    /** set.discard; true if it was there */
    bool Discard(int64_t key, int64_t hash);
    bool Contains(int64_t key, int64_t hash) const;
    /** set.pop (from the search finger) */
    int64_t Pop();
    /** set |= other (set_merge); on an empty set this is set(other) */
    void Merge(const PySet& other);
    /** Keys in iteration order. */
    std::vector<int64_t> Keys() const;
    size_t Size() const
    {
        return m_used;
    }

    // tuples (q, r)
    void AddHex(const Hex& h)
    {
        Add(KeyHex(h), HashHex(h));
    }

    bool DiscardHex(const Hex& h)
    {
        return Discard(KeyHex(h), HashHex(h));
    }

    bool HasHex(const Hex& h) const
    {
        return Contains(KeyHex(h), HashHex(h));
    }

    Hex PopHex()
    {
        return HexKey(Pop());
    }

    std::vector<Hex> Hexes() const;

    // ints
    void AddInt(int64_t v)
    {
        Add(v, HashInt(v));
    }

    std::vector<int> Ints() const;

  private:
    enum State : uint8_t
    {
        EMPTY,
        ACTIVE,
        DUMMY
    };

    struct Entry
    {
        State st{EMPTY};
        int64_t key{0};
        int64_t hash{0};
    };

    size_t Lookup(int64_t key, int64_t hash) const;  ///< slot of the key, or of the empty slot ending the probe
    void Resize(size_t minused);
    static void InsertClean(std::vector<Entry>& t, size_t mask, int64_t key, int64_t hash);

    std::vector<Entry> m_t = std::vector<Entry>(8);
    size_t m_mask{7};
    size_t m_fill{0};  ///< active and dummy slots
    size_t m_used{0};  ///< active slots
    size_t m_finger{0};
};

/** Iteration order of set(seq) for ints and for (q, r) tuples, seq in insertion order. */
std::vector<int> PySetOrder(const std::vector<int>& seq);
std::vector<Hex> PySetOrder(const std::vector<Hex>& seq);
/** Iteration order of set(a) | set(b), a and b in insertion order. */
std::vector<int> PySetUnionOrder(const std::vector<int>& a, const std::vector<int>& b);

/** Split a CSV line on commas (no quoting in the files of this project). */
std::vector<std::string> SplitCsv(const std::string& line);

} // namespace p0

#endif

#ifndef WSN_P0_JSON_H
#define WSN_P0_JSON_H

// A JSON value written as Python's json.dump(obj, f, indent=1) writes it (keys in insertion order, floats as repr), so the
// C++ ports write the same summaries as the Python scripts (chatlog 496-497).

#include "p0-util.h"

#include <cmath>
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

namespace p0
{

class Json
{
  public:
    enum Kind
    {
        NUL,
        BOOL,
        INT,
        FLOAT,
        STR,
        ARR,
        OBJ
    };

    static Json Null()
    {
        return Json(NUL);
    }

    static Json Bool(bool v)
    {
        Json j(BOOL);
        j.m_b = v;
        return j;
    }

    static Json Int(int64_t v)
    {
        Json j(INT);
        j.m_i = v;
        return j;
    }

    static Json Float(double v)
    {
        Json j(FLOAT);
        j.m_f = v;
        return j;
    }

    static Json Str(const std::string& v)
    {
        Json j(STR);
        j.m_s = v;
        return j;
    }

    static Json Arr()
    {
        return Json(ARR);
    }

    static Json Obj()
    {
        return Json(OBJ);
    }

    /** A list of ints, e.g. a cell [q, r]. */
    static Json Ints(const std::vector<int64_t>& v)
    {
        Json j(ARR);
        for (int64_t x : v)
        {
            j.Push(Int(x));
        }
        return j;
    }

    Json& Add(const std::string& key, const Json& v)
    {
        m_o.emplace_back(key, v);
        return *this;
    }

    /** Append the entries of another object. */
    Json& Extend(const Json& other)
    {
        m_o.insert(m_o.end(), other.m_o.begin(), other.m_o.end());
        return *this;
    }

    Json& Push(const Json& v)
    {
        m_a.push_back(v);
        return *this;
    }

    std::string Dump() const
    {
        std::string out;
        Write(out, 0);
        return out;
    }

  private:
    explicit Json(Kind k)
        : m_k(k)
    {
    }

    static std::string Quote(const std::string& s)
    {
        std::string o = "\"";
        for (char c : s)
        {
            if (c == '"' || c == '\\')
            {
                o += '\\';
                o += c;
            }
            else if (c == '\n')
            {
                o += "\\n";
            }
            else
            {
                o += c;
            }
        }
        return o + "\"";
    }

    void Write(std::string& out, int level) const
    {
        switch (m_k)
        {
        case NUL:
            out += "null";
            return;
        case BOOL:
            out += m_b ? "true" : "false";
            return;
        case INT:
            out += std::to_string(m_i);
            return;
        case FLOAT:
            if (std::isnan(m_f))
            {
                out += "NaN";
            }
            else if (std::isinf(m_f))
            {
                out += m_f > 0 ? "Infinity" : "-Infinity";
            }
            else
            {
                out += PyRepr(m_f);
            }
            return;
        case STR:
            out += Quote(m_s);
            return;
        case ARR: {
            if (m_a.empty())
            {
                out += "[]";
                return;
            }
            std::string ind = "\n" + std::string(level + 1, ' ');
            out += "[";
            for (size_t i = 0; i < m_a.size(); ++i)
            {
                out += (i ? "," : "") + ind;
                m_a[i].Write(out, level + 1);
            }
            out += "\n" + std::string(level, ' ') + "]";
            return;
        }
        case OBJ: {
            if (m_o.empty())
            {
                out += "{}";
                return;
            }
            std::string ind = "\n" + std::string(level + 1, ' ');
            out += "{";
            for (size_t i = 0; i < m_o.size(); ++i)
            {
                out += (i ? "," : "") + ind + Quote(m_o[i].first) + ": ";
                m_o[i].second.Write(out, level + 1);
            }
            out += "\n" + std::string(level, ' ') + "}";
            return;
        }
        }
    }

    Kind m_k;
    bool m_b{false};
    int64_t m_i{0};
    double m_f{0};
    std::string m_s;
    std::vector<Json> m_a;
    std::vector<std::pair<std::string, Json>> m_o;
};

} // namespace p0

#endif

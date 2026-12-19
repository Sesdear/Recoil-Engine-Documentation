// Standalone C++20 S3O reader/validator for Recoil Engine's model format.
// No engine headers or third-party dependencies. Little-endian on-disk format.
//
// Build:
//   g++ -std=c++20 -O2 -Wall -Wextra tools/s3o/s3o_reader.cpp -o s3o_reader
// Usage:
//   ./s3o_reader model.s3o [--dump] [--strict] [--quiet]

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace s3o {

constexpr std::size_t HEADER_SIZE = 52;
constexpr std::size_t PIECE_SIZE = 52;
constexpr std::size_t VERTEX_SIZE = 32;
constexpr int MAX_PIECES_PER_MODEL = 65534;
constexpr int INITIAL_PIECE_POOL_SIZE = 3840 * 16; // 61440
constexpr std::uint8_t MAGIC[12] = {'S', 'p', 'r', 'i', 'n', 'g', ' ',
                                    'u', 'n', 'i', 't', '\0'};
constexpr std::uint32_t INDEX_END = 0xFFFFFFFFu;

enum PrimitiveType : int {
    PRIM_TRIANGLES = 0,
    PRIM_TRIANGLE_STRIP = 1,
    PRIM_QUADS = 2,
};

struct Header {
    std::uint8_t magic[12]{};
    std::int32_t version = 0;
    float radius = 0.0f;
    float height = 0.0f;
    float midx = 0.0f;
    float midy = 0.0f;
    float midz = 0.0f;
    std::int32_t rootPiece = 0;
    std::int32_t collisionData = 0;
    std::int32_t texture1 = 0;
    std::int32_t texture2 = 0;
};

struct Vertex {
    float xpos = 0.0f, ypos = 0.0f, zpos = 0.0f;
    float xnormal = 0.0f, ynormal = 1.0f, znormal = 0.0f;
    float texu = 0.0f, texv = 0.0f;
};

struct Piece {
    std::string name;
    std::vector<std::uint32_t> indices;
    std::vector<Vertex> vertices;
    std::vector<Piece> children;
    float xoffset = 0.0f, yoffset = 0.0f, zoffset = 0.0f;
    int vertexType = 0;
    int primitiveType = PRIM_TRIANGLES;
    int collisionData = 0;
    std::uint32_t sourceOffset = 0;
};

struct Model {
    Header header;
    std::string texture1;
    std::string texture2;
    Piece root;
    std::size_t pieceCount = 0;
};

struct Issue {
    enum class Severity { Error, Warning, Info };
    Severity severity;
    std::string code;
    std::string message;
    std::string piece;
};

class Reader {
public:
    explicit Reader(const std::vector<std::uint8_t>& bytes) : buf(bytes) {}

    bool parse(Model& out, std::string& error) {
        if (buf.size() < HEADER_SIZE) {
            error = "truncated header: " + std::to_string(buf.size()) + " bytes, need " + std::to_string(HEADER_SIZE);
            return false;
        }
        std::memcpy(out.header.magic, buf.data(), 12);
        if (std::memcmp(out.header.magic, MAGIC, 12) != 0) {
            error = "bad magic (expected \"Spring unit\\0\")";
            return false;
        }
        out.header.version       = readI32(12);
        out.header.radius        = readF32(16);
        out.header.height        = readF32(20);
        out.header.midx          = readF32(24);
        out.header.midy          = readF32(28);
        out.header.midz          = readF32(32);
        out.header.rootPiece     = readI32(36);
        out.header.collisionData = readI32(40);
        out.header.texture1      = readI32(44);
        out.header.texture2      = readI32(48);

        if (out.header.rootPiece < 0) {
            error = "negative rootPiece offset " + std::to_string(out.header.rootPiece);
            return false;
        }
        if (out.header.texture1 != 0) {
            if (!readCString(out.header.texture1, "texture1", out.texture1, error)) return false;
        }
        if (out.header.texture2 != 0) {
            if (!readCString(out.header.texture2, "texture2", out.texture2, error)) return false;
        }

        seen.clear();
        parsedPieces = 0;
        return parsePiece(out.header.rootPiece, out.root, error);
    }

private:
    const std::vector<std::uint8_t>& buf;
    std::unordered_set<std::uint32_t> seen;
    std::size_t parsedPieces = 0;

    std::uint32_t readU32(std::size_t off) const {
        return (static_cast<std::uint32_t>(buf[off + 0]) << 0) |
               (static_cast<std::uint32_t>(buf[off + 1]) << 8) |
               (static_cast<std::uint32_t>(buf[off + 2]) << 16) |
               (static_cast<std::uint32_t>(buf[off + 3]) << 24);
    }
    std::int32_t readI32(std::size_t off) const { return static_cast<std::int32_t>(readU32(off)); }
    float readF32(std::size_t off) const { return std::bit_cast<float>(readU32(off)); }

    bool rangeOk(std::int64_t offset, std::int64_t size, const std::string& what, std::string& error) const {
        if (offset < 0 || size < 0 || static_cast<std::uint64_t>(offset) > buf.size() ||
            static_cast<std::uint64_t>(size) > buf.size() - static_cast<std::uint64_t>(offset)) {
            error = what + " out of bounds";
            return false;
        }
        return true;
    }

    bool readCString(std::size_t off, const std::string& what,
                     std::string& out, std::string& error) const {
        if (off >= buf.size()) {
            error = what + ": string offset out of bounds";
            return false;
        }
        auto begin = buf.begin() + static_cast<std::ptrdiff_t>(off);
        auto end = std::find(begin, buf.end(), std::uint8_t{0});
        if (end == buf.end()) {
            error = what + ": unterminated string";
            return false;
        }
        out.assign(reinterpret_cast<const char*>(&*begin), static_cast<std::size_t>(end - begin));
        return true;
    }

    bool parsePiece(std::int32_t offset, Piece& piece, std::string& error) {
        if (offset < 0) {
            error = "negative piece offset";
            return false;
        }
        const auto uoff = static_cast<std::uint32_t>(offset);
        if (seen.contains(uoff)) {
            error = "piece offset " + std::to_string(offset) + " referenced more than once (cycle or shared piece)";
            return false;
        }
        if (!rangeOk(offset, PIECE_SIZE, "piece header at offset " + std::to_string(offset), error)) return false;
        seen.insert(uoff);
        ++parsedPieces;
        if (parsedPieces > MAX_PIECES_PER_MODEL) {
            error = "too many pieces (> " + std::to_string(MAX_PIECES_PER_MODEL) + ")";
            return false;
        }
        piece.sourceOffset = uoff;

        const std::size_t base = static_cast<std::size_t>(offset);
        const std::int32_t nameOff         = readI32(base + 0);
        const std::int32_t numChildren     = readI32(base + 4);
        const std::int32_t childrenOff     = readI32(base + 8);
        const std::int32_t numVertices     = readI32(base + 12);
        const std::int32_t verticesOff     = readI32(base + 16);
        piece.vertexType                   = readI32(base + 20);
        piece.primitiveType                = readI32(base + 24);
        const std::int32_t vertexTableSize = readI32(base + 28);
        const std::int32_t vertexTableOff  = readI32(base + 32);
        piece.collisionData                = readI32(base + 36);
        piece.xoffset                      = readF32(base + 40);
        piece.yoffset                      = readF32(base + 44);
        piece.zoffset                      = readF32(base + 48);

        if (nameOff < 0) {
            error = "negative piece name offset";
            return false;
        }
        if (!readCString(static_cast<std::size_t>(nameOff), "piece name", piece.name, error)) return false;
        if (numChildren < 0 || numVertices < 0 || vertexTableSize < 0) {
            error = "piece '" + piece.name + "' has a negative count";
            return false;
        }

        if (numVertices > 0) {
            if (!rangeOk(verticesOff, static_cast<std::int64_t>(numVertices) * VERTEX_SIZE,
                         "piece '" + piece.name + "' vertices", error)) return false;
            piece.vertices.resize(static_cast<std::size_t>(numVertices));
            for (std::int32_t i = 0; i < numVertices; ++i) {
                const std::size_t vo = static_cast<std::size_t>(verticesOff) + static_cast<std::size_t>(i) * VERTEX_SIZE;
                Vertex& v = piece.vertices[static_cast<std::size_t>(i)];
                v.xpos = readF32(vo + 0);  v.ypos = readF32(vo + 4);  v.zpos = readF32(vo + 8);
                v.xnormal = readF32(vo + 12); v.ynormal = readF32(vo + 16); v.znormal = readF32(vo + 20);
                v.texu = readF32(vo + 24); v.texv = readF32(vo + 28);
            }
        }

        if (vertexTableSize > 0) {
            if (!rangeOk(vertexTableOff, static_cast<std::int64_t>(vertexTableSize) * 4,
                         "piece '" + piece.name + "' index table", error)) return false;
            piece.indices.resize(static_cast<std::size_t>(vertexTableSize));
            for (std::int32_t i = 0; i < vertexTableSize; ++i) {
                piece.indices[static_cast<std::size_t>(i)] =
                    readU32(static_cast<std::size_t>(vertexTableOff) + static_cast<std::size_t>(i) * 4);
            }
        }

        if (numChildren > 0) {
            if (!rangeOk(childrenOff, static_cast<std::int64_t>(numChildren) * 4,
                         "piece '" + piece.name + "' children table", error)) return false;
            piece.children.resize(static_cast<std::size_t>(numChildren));
            for (std::int32_t i = 0; i < numChildren; ++i) {
                const std::int32_t childOff = readI32(static_cast<std::size_t>(childrenOff) + static_cast<std::size_t>(i) * 4);
                if (!parsePiece(childOff, piece.children[static_cast<std::size_t>(i)], error)) return false;
            }
        }
        return true;
    }
};

bool finite(float f) { return std::isfinite(f); }

std::vector<Issue> validate(const Model& model) {
    std::vector<Issue> issues;
    const auto add = [&](Issue::Severity sev, const std::string& code, const std::string& msg,
                         const std::string& piece = {}) {
        issues.push_back({sev, code, msg, piece});
    };

    if (model.header.version != 0)
        add(Issue::Severity::Warning, "version", "version is " + std::to_string(model.header.version) + ", documented value is 0");
    if (model.header.collisionData != 0)
        add(Issue::Severity::Error, "collision_data", "header collisionData must be 0");
    if (!finite(model.header.radius) || !finite(model.header.height))
        add(Issue::Severity::Error, "header_nonfinite", "radius or height is NaN/Inf");
    if (model.header.radius <= 0.01f)
        add(Issue::Severity::Info, "radius_fallback", "radius <= 0.01, engine computes fallback from bounds");
    if (model.header.height <= 0.01f)
        add(Issue::Severity::Info, "height_fallback", "height <= 0.01, engine computes fallback from bounds");
    if (model.texture1.empty())
        add(Issue::Severity::Warning, "no_texture1", "texture1 is empty");
    if (model.texture2.empty())
        add(Issue::Severity::Warning, "no_texture2", "texture2 is empty");

    if (model.pieceCount > MAX_PIECES_PER_MODEL)
        add(Issue::Severity::Error, "too_many_pieces", "piece count exceeds MAX_PIECES_PER_MODEL");
    else if (model.pieceCount > INITIAL_PIECE_POOL_SIZE)
        add(Issue::Severity::Warning, "piece_pool", "piece count exceeds initial piece pool of 61440");

    std::unordered_map<std::string, int> names;
    int flatIndex = 0;
    auto visit = [&](auto&& self, const Piece& piece) -> void {
        const std::string& pname = piece.name;
        if (piece.name.empty())
            add(Issue::Severity::Warning, "empty_name", "piece has an empty name", pname);
        if (auto it = names.find(piece.name); it != names.end())
            add(Issue::Severity::Warning, "duplicate_name", "duplicate name (first index " + std::to_string(it->second) + ")", pname);
        else
            names.emplace(piece.name, flatIndex);
        ++flatIndex;

        if (piece.vertexType != 0)
            add(Issue::Severity::Warning, "vertex_type", "vertexType=" + std::to_string(piece.vertexType) + " (engine ignores it, expects 0)", pname);
        if (piece.collisionData != 0)
            add(Issue::Severity::Error, "piece_collision_data", "piece collisionData must be 0", pname);
        if (piece.primitiveType < 0 || piece.primitiveType > 2)
            add(Issue::Severity::Warning, "unknown_primitive", "unknown primitiveType " + std::to_string(piece.primitiveType), pname);
        if (!finite(piece.xoffset) || !finite(piece.yoffset) || !finite(piece.zoffset))
            add(Issue::Severity::Error, "nonfinite_offset", "piece offset is NaN/Inf", pname);

        const auto nv = static_cast<std::uint64_t>(piece.vertices.size());
        std::size_t badNormals = 0;
        for (const auto& v : piece.vertices) {
            if (!finite(v.xpos) || !finite(v.ypos) || !finite(v.zpos)) {
                add(Issue::Severity::Error, "nonfinite_position", "vertex position is NaN/Inf", pname);
                break;
            }
        }
        for (const auto& v : piece.vertices) {
            if (!finite(v.texu) || !finite(v.texv)) {
                add(Issue::Severity::Error, "nonfinite_uv", "vertex UV is NaN/Inf", pname);
                break;
            }
        }
        for (const auto& v : piece.vertices) {
            const float len2 = v.xnormal * v.xnormal + v.ynormal * v.ynormal + v.znormal * v.znormal;
            if (!finite(v.xnormal) || !finite(v.ynormal) || !finite(v.znormal) ||
                len2 < 1e-12f || std::fabs(len2 - 1.0f) > 0.05f) {
                ++badNormals;
            }
        }
        if (badNormals)
            add(Issue::Severity::Warning, "bad_normals", std::to_string(badNormals) + " of " + std::to_string(nv) + " normals are invalid", pname);

        const std::size_t ni = piece.indices.size();
        auto checkRange = [&](bool allowMarker) -> bool {
            for (auto idx : piece.indices) {
                if (allowMarker && idx == INDEX_END) continue;
                if (idx >= nv) {
                    add(Issue::Severity::Error, "index_range", "index " + std::to_string(idx) + " out of range (numVertices=" + std::to_string(nv) + ")", pname);
                    return false;
                }
            }
            return true;
        };
        if (piece.primitiveType == PRIM_TRIANGLES) {
            if (ni % 3 != 0)
                add(Issue::Severity::Error, "triangle_count", "index count " + std::to_string(ni) + " is not a multiple of 3", pname);
            checkRange(false);
        } else if (piece.primitiveType == PRIM_TRIANGLE_STRIP) {
            if (ni < 3)
                add(Issue::Severity::Warning, "strip_too_short", "strip has fewer than 3 indices; engine clears geometry", pname);
            else
                add(Issue::Severity::Warning, "strip_engine_bug", "2026.11.11 Trianglize prepends 3*n zero indices and does not alternate winding for strips", pname);
            checkRange(true);
        } else if (piece.primitiveType == PRIM_QUADS) {
            if (ni % 4 != 0)
                add(Issue::Severity::Error, "quad_count", "index count " + std::to_string(ni) + " is not a multiple of 4; engine clears geometry", pname);
            checkRange(false);
        } else {
            checkRange(true);
        }
        if (!ni && !piece.vertices.empty())
            add(Issue::Severity::Info, "no_geometry", "piece has vertices but no indices", pname);
        for (const Piece& child : piece.children)
            self(self, child);
    };
    visit(visit, model.root);
    return issues;
}

} // namespace s3o

static std::string severityName(s3o::Issue::Severity s) {
    switch (s) {
        case s3o::Issue::Severity::Error: return "ERROR";
        case s3o::Issue::Severity::Warning: return "WARNING";
        case s3o::Issue::Severity::Info: return "INFO";
    }
    return "INFO";
}

static void dumpPiece(const s3o::Piece& p, int depth, const std::vector<double>& points) {
    std::ostringstream indent;
    for (int i = 0; i < depth; ++i) indent << "  ";
    std::size_t triangles = 0;
    if (p.primitiveType == s3o::PRIM_TRIANGLES) triangles = p.indices.size() / 3;
    else if (p.primitiveType == s3o::PRIM_QUADS) triangles = (p.indices.size() / 4) * 2;
    std::cout << indent.str() << "- " << (p.name.empty() ? "<empty>" : p.name)
              << " @0x" << std::hex << p.sourceOffset << std::dec
              << ": vertices=" << p.vertices.size()
              << " indices=" << p.indices.size()
              << " prim=" << p.primitiveType
              << " triangles~" << triangles
              << " pos=(" << p.xoffset << ", " << p.yoffset << ", " << p.zoffset << ")\n";
    for (const auto& c : p.children) dumpPiece(c, depth + 1, points);
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "usage: " << (argc > 0 ? argv[0] : "s3o_reader")
                  << " <model.s3o> [--strict] [--quiet] [--dump]\n";
        return 2;
    }
    std::string path;
    bool strict = false, quiet = false, dump = false;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--strict") strict = true;
        else if (arg == "--quiet") quiet = true;
        else if (arg == "--dump") dump = true;
        else if (arg == "--help" || arg == "-h") {
            std::cout << "usage: " << argv[0] << " <model.s3o> [--strict] [--quiet] [--dump]\n";
            return 0;
        } else if (path.empty()) path = arg;
        else { std::cerr << "unexpected argument: " << arg << "\n"; return 2; }
    }
    if (path.empty()) {
        std::cerr << "missing model path\n";
        return 2;
    }

    std::ifstream in(path, std::ios::binary);
    if (!in) {
        std::cerr << "ERROR: cannot open " << path << "\n";
        return 1;
    }
    std::vector<std::uint8_t> data((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    if (!in.good() && !in.eof()) {
        std::cerr << "ERROR: failed reading " << path << "\n";
        return 1;
    }

    s3o::Model model;
    std::string error;
    s3o::Reader reader(data);
    if (!reader.parse(model, error)) {
        std::cerr << "PARSE ERROR: " << error << "\n";
        return 1;
    }
    model.pieceCount = 0;
    std::size_t maxDepth = 0;
    auto countAndDepth = [&](auto&& self, const s3o::Piece& p, std::size_t depth) -> void {
        ++model.pieceCount;
        maxDepth = std::max(maxDepth, depth);
        for (const auto& c : p.children) self(self, c, depth + 1);
    };
    countAndDepth(countAndDepth, model.root, 1);

    const auto issues = s3o::validate(model);
    std::size_t errors = 0, warnings = 0;
    for (const auto& issue : issues) {
        if (issue.severity == s3o::Issue::Severity::Error) ++errors;
        if (issue.severity == s3o::Issue::Severity::Warning) ++warnings;
    }

    if (!quiet) {
        std::cout << "S3O model: " << path << " (" << data.size() << " bytes)\n";
        std::cout << "  magic: \"Spring unit\\0\" (12 bytes)\n";
        std::cout << "  version: " << model.header.version << "\n";
        std::cout << "  radius: " << model.header.radius << "  height: " << model.header.height
                  << "  midpos: (" << model.header.midx << ", " << model.header.midy << ", " << model.header.midz << ")\n";
        std::cout << "  textures: tex1=\"" << model.texture1 << "\" tex2=\"" << model.texture2 << "\"\n";
        std::cout << "  pieces: " << model.pieceCount << "  maxDepth: " << maxDepth << "\n";
        if (dump) dumpPiece(model.root, 0, {});
        std::cout << "  validation: " << (errors == 0 ? "OK" : "FAILED")
                  << " (errors=" << errors << ", warnings=" << warnings << ")\n";
        for (const auto& issue : issues) {
            std::cout << "    " << severityName(issue.severity) << ": " << issue.code;
            if (!issue.piece.empty()) std::cout << " [piece '" << issue.piece << "']";
            std::cout << ": " << issue.message << "\n";
        }
    }
    return (errors > 0 || (strict && warnings > 0)) ? 1 : 0;
}

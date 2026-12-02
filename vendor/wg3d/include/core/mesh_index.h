#pragma once

// Stable, dense mesh identifiers for batching.
//
// A DrawGroup is keyed by whatever pointer identifies the renderer, which is
// fine for grouping but useless as a key that outlives one frame's pointers or
// that a GPU-side batch cache can store. MeshIndex turns "this resource" into a
// small integer: IDs start at 1 (0 means "no mesh"), a given pointer always maps
// to the same ID for the index's lifetime, and IDs are handed out in first-seen
// order so two runs over the same scene produce the same numbering.
//
// Deliberately pointer-keyed and non-owning: it never dereferences the resource
// and never keeps it alive. Ownership stays with the model/renderer.

#include <cstddef>
#include <cstdint>
#include <unordered_map>
#include <vector>

class MeshIndex {
public:
    uint32_t idFor(const void* resource) {
        if (!resource) return 0;
        const auto it = ids_.find(resource);
        if (it != ids_.end()) return it->second;
        const uint32_t id = static_cast<uint32_t>(owners_.size()) + 1u;
        owners_.push_back(resource);
        ids_.emplace(resource, id);
        return id;
    }

    const void* resourceFor(uint32_t id) const {
        if (id == 0 || id > owners_.size()) return nullptr;
        return owners_[id - 1];
    }

    bool contains(uint32_t id) const { return id != 0 && id <= owners_.size(); }

    size_t size() const { return owners_.size(); }

    void clear() {
        ids_.clear();
        owners_.clear();
    }

private:
    std::unordered_map<const void*, uint32_t> ids_;
    std::vector<const void*> owners_;
};

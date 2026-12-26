#pragma once

// Step 28: resource handles.
//
// A handle is (index, generation), never a raw pointer. Slots are reused after
// release, so the generation is what makes a stale handle fail loudly instead
// of silently pointing at a different resource that happens to sit in the same
// slot. Two counters are kept apart on purpose:
//   loadCount()  how many times the loader actually ran
//   refCount(h)  how many live handles point at that slot
// Sharing one asset between two objects must show loadCount == 1, refCount == 2.

#include <cstdint>
#include <exception>
#include <functional>
#include <future>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>

#include "wg3d/version.h"

template <typename T>
struct WG3D_EXPERIMENTAL ResourceHandle {
    uint32_t index = 0xFFFFFFFFu;
    uint32_t generation = 0;
    bool valid() const { return index != 0xFFFFFFFFu; }
    bool operator==(const ResourceHandle& o) const {
        return index == o.index && generation == o.generation;
    }
};

template <typename T>
class WG3D_EXPERIMENTAL ResourceManager {
public:
    // Loader returns nullptr on failure and fills `error`.
    using Loader = std::function<std::unique_ptr<T>(const std::string&, std::string&)>;

    explicit ResourceManager(Loader loader) : loader_(std::move(loader)) {}

    // One key per file: "a/b.wgm" and "a\\b.wgm" (or a different case on
    // Windows) must resolve to the same slot, otherwise one model gets loaded
    // and drawn twice, each copy with its own state. Keep '/' on OHOS/macOS:
    // backslash is not a path separator there.
    static std::string normalizeKey(std::string p) {
        for (char& c : p) {
#if defined(_WIN32)
            if (c == '/') c = '\\';
#endif
            if (c >= 'A' && c <= 'Z') c = (char)(c - 'A' + 'a');
        }
        return p;
    }

    ResourceHandle<T> Acquire(const std::string& rawPath) {
        // 0.191: a successful Acquire/Adopt after a failed one used to leave
        // the old error() text behind forever. Clear at entry; failures below
        // set the new message.
        error_.clear();
        const std::string path = normalizeKey(rawPath);
        auto it = byPath_.find(path);
        if (it != byPath_.end()) {
            Slot& s = slots_[it->second];
            ++s.refCount;
            ResourceHandle<T> h;
            h.index = it->second;
            h.generation = s.generation;
            return h;
        }
        uint32_t index;
        if (!freeList_.empty()) {
            index = freeList_.back();
            freeList_.pop_back();
        } else {
            index = static_cast<uint32_t>(slots_.size());
            slots_.push_back(Slot{});
        }
        Slot& s = slots_[index];
        ++s.generation;
        std::string err;
        std::unique_ptr<T> res;
        // v0.207: Acquire popped `index` off freeList_ before calling the
        // loader. If the loader threw (a custom loader, bad_alloc, etc.) the
        // slot was never returned to freeList_ and the exception escaped; the
        // next Acquire allocated a fresh slot, leaking one Slot for every
        // throwing load. Catch, record error_ and recycle the slot instead.
        // v0.209: do not keep `s` across the loader call. A loader that
        // re-enters Acquire can grow slots_ and reallocate the vector, which
        // left the outer `s` reference dangling and corrupted the heap when
        // the outer load committed its fields.
        try {
            res = loader_(path, err);
        } catch (const std::exception& e) {
            err = e.what();
            res.reset();
        } catch (...) {
            err = "loader threw an unknown exception";
            res.reset();
        }
        if (!res) {
            error_ = err.empty() ? ("load failed: " + path) : err;
            freeList_.push_back(index);
            return ResourceHandle<T>{};
        }
        ++loadCount_;
        // v0.211: a loader that re-enters Acquire() for the SAME path installs
        // its own slot and byPath_ entry before returning. The outer call used
        // to overwrite byPath_[path] with its preallocated slot, orphaning the
        // inner resource from the path map (liveCount reached 0 while a handle
        // still resolved, and the next Acquire loaded a duplicate resource).
        // Share the already-installed slot and recycle the outer slot instead.
        const auto installed = byPath_.find(path);
        if (installed != byPath_.end()) {
            const uint32_t installedIndex = installed->second;
            Slot& existing = slots_[installedIndex];
            ++existing.refCount;
            freeList_.push_back(index);
            error_.clear();
            ResourceHandle<T> h;
            h.index = installedIndex;
            h.generation = existing.generation;
            return h;
        }
        Slot& slot = slots_[index];
        slot.resource = std::move(res);
        slot.path = path;
        slot.refCount = 1;
        byPath_[path] = index;
        // A re-entrant child acquire may have recorded an error; this outer
        // Acquire succeeded, so it must not leave that stale error behind.
        error_.clear();
        ResourceHandle<T> h;
        h.index = index;
        h.generation = slot.generation;
        return h;
    }

    // Takes over an instance that was loaded before the manager existed, e.g.
    // the model the CLI parses at startup. Ownership moves to the manager and
    // the call counts as one load. If the path is already known the incoming
    // instance is dropped and the existing slot is shared instead.
    ResourceHandle<T> Adopt(const std::string& rawPath, std::unique_ptr<T> resource) {
        error_.clear();
        const std::string path = normalizeKey(rawPath);
        if (!resource) {
            error_ = "adopt: null resource";
            return ResourceHandle<T>{};
        }
        auto it = byPath_.find(path);
        if (it != byPath_.end()) {
            Slot& s = slots_[it->second];
            ++s.refCount;
            ResourceHandle<T> h;
            h.index = it->second;
            h.generation = s.generation;
            return h;
        }
        uint32_t index;
        if (!freeList_.empty()) {
            index = freeList_.back();
            freeList_.pop_back();
        } else {
            index = static_cast<uint32_t>(slots_.size());
            slots_.push_back(Slot{});
        }
        Slot& s = slots_[index];
        ++s.generation;
        ++loadCount_;
        s.resource = std::move(resource);
        s.path = path;
        s.refCount = 1;
        byPath_[path] = index;
        ResourceHandle<T> h;
        h.index = index;
        h.generation = s.generation;
        return h;
    }

    // Signature is async-shaped from day one; this version completes inline so
    // callers written against the future API do not have to change later.
    // v0.210: run Acquire() now and return an already-ready future.
    // std::async(std::launch::deferred, [this, path]) deferred the call until
    // future::get(), after ResourceManager could already be destroyed; the
    // captured raw `this` was then dereferenced (probe aborted with UAF). A
    // promise keeps the exact future API without tying the work to `this`.
    std::future<ResourceHandle<T>> AcquireAsync(std::string path) {
        std::promise<ResourceHandle<T>> completed;
        completed.set_value(Acquire(path));
        return completed.get_future();
    }

    bool Release(ResourceHandle<T> h) {
        if (!h.valid() || h.index >= slots_.size()) return false;
        Slot& s = slots_[h.index];
        if (s.generation != h.generation || s.refCount == 0) return false;
        if (--s.refCount > 0) return true;
        // v0.213: make the slot, path map and free list consistent before the
        // resource destructor runs, and keep the resource alive in a local so
        // re-entrant Acquire() can recycle this slot (or grow slots_) without
        // leaving a dangling Slot& behind for path.clear()/freeList_.
        std::unique_ptr<T> doomed = std::move(s.resource);
        byPath_.erase(s.path);
        s.path.clear();
        freeList_.push_back(h.index);
        ++unloadCount_;
        return true;
    }

    T* Get(ResourceHandle<T> h) {
        if (!h.valid() || h.index >= slots_.size()) return nullptr;
        Slot& s = slots_[h.index];
        if (s.generation != h.generation) return nullptr;
        return s.resource.get();
    }

    int refCount(ResourceHandle<T> h) const {
        if (!h.valid() || h.index >= slots_.size()) return 0;
        const Slot& s = slots_[h.index];
        return s.generation == h.generation ? static_cast<int>(s.refCount) : 0;
    }

    int loadCount() const { return loadCount_; }
    int unloadCount() const { return unloadCount_; }
    size_t slotCount() const { return slots_.size(); }      // slots allocated ever
    size_t liveCount() const { return byPath_.size(); }
    uint32_t generationOf(uint32_t index) const {
        return index < slots_.size() ? slots_[index].generation : 0;
    }
    const std::string& error() const { return error_; }

private:
    struct Slot {
        std::unique_ptr<T> resource;
        uint32_t refCount = 0;
        uint32_t generation = 0;
        std::string path;
    };

    Loader loader_;
    std::vector<Slot> slots_;
    std::vector<uint32_t> freeList_;
    std::unordered_map<std::string, uint32_t> byPath_;
    int loadCount_ = 0;
    int unloadCount_ = 0;
    std::string error_;
};

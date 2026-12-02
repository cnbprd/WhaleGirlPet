#pragma once

// Borrowed idea: one place resolves "who provides X" so modules never hold a
// pointer to the whole engine. Deliberately narrow: synchronous, single thread,
// type-erased by static counter, no ownership, no lifetime magic.
//
// Rule: register STATELESS services only. The manager owns resources; the
// locator just lets a module find it without depending on Runtime's layout.

#include <cstddef>
#include <unordered_map>

class ServiceLocator {
public:
    template <typename T>
    void Register(T* service) {
        if (!service) {
            map_.erase(Key<T>());  // registering nullptr means "not provided"
            return;
        }
        map_[Key<T>()] = service;
    }

    template <typename T>
    T* Get() const {
        auto it = map_.find(Key<T>());
        return it == map_.end() ? nullptr : static_cast<T*>(it->second);
    }

    template <typename T>
    bool Has() const {
        return map_.find(Key<T>()) != map_.end();
    }

    template <typename T>
    void Unregister() {
        map_.erase(Key<T>());
    }

    bool empty() const { return map_.empty(); }
    size_t size() const { return map_.size(); }

private:
    template <typename T>
    static std::size_t Key() {
        static const char tag = 0;
        return reinterpret_cast<std::size_t>(&tag);
    }

    std::unordered_map<std::size_t, void*> map_;
};

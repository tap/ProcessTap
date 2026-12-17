// Copyright 2026 Timothy Place
//
// One value from one thread to one other. Design: example/design/threads.md, the mailbox
// (MON-U05). The order of the steps is the design's model's; change neither alone.

#ifndef MONITOR_MAILBOX_H
#define MONITOR_MAILBOX_H

#include <array>
#include <atomic>
#include <cstdint>
#include <type_traits>

namespace monitor {

/// A triple buffer: each side owns a slot and exchanges it with the one in the middle. One
/// thread posts and one other takes; the newest value wins and neither waits.
template <typename T>
class mailbox {
    static_assert(std::is_trivially_copyable<T>::value, "a value is copied byte by byte");
    static_assert(std::atomic<std::uint32_t>::is_always_lock_free, "neither side may wait for a lock");

  public:
    /// The posting thread only. A value not yet taken is replaced.
    void post(const T& value) noexcept {
        m_slots[m_poster] = value;
        m_poster = m_middle.exchange(m_poster | k_fresh, std::memory_order_acq_rel) & k_slot;
    }

    /// The taking thread only. Whether a value was posted since the last one taken; if so
    /// `value` is the newest.
    bool take(T& value) noexcept {
        if ((m_middle.load(std::memory_order_acquire) & k_fresh) == 0u) {
            return false; // without this look, the exchange would hand back an old slot as new
        }
        m_taker = m_middle.exchange(m_taker, std::memory_order_acq_rel) & k_slot;
        value = m_slots[m_taker];
        return true;
    }

    /// Empty again. Not beside any other call.
    void reset() noexcept {
        m_middle.store(1, std::memory_order_relaxed);
        m_poster = 0;
        m_taker = 2;
    }

  private:
    static constexpr std::uint32_t k_slot = 3;  // the bits that name a slot
    static constexpr std::uint32_t k_fresh = 4; // set when the middle slot has not been taken

    std::array<T, 3> m_slots{};
    std::atomic<std::uint32_t> m_middle{1};
    std::uint32_t m_poster = 0; // the poster's own
    std::uint32_t m_taker = 2;  // the taker's own
};

} // namespace monitor

#endif

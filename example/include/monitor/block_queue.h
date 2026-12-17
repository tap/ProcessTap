// Copyright 2026 Timothy Place
//
// A ring between one thread that pushes and one that pops. Design: example/design/threads.md,
// the queue (MON-U04). The order of the steps is the design's model's; change neither alone.

#ifndef MONITOR_BLOCK_QUEUE_H
#define MONITOR_BLOCK_QUEUE_H

#include <array>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <type_traits>

namespace monitor {

/// `Size` values of `T` in a ring. One thread pushes, an interrupt counting as one, and one
/// other pops; neither waits. A push into a full ring drops the value and counts it.
template <typename T, std::size_t Size>
class block_queue {
    static_assert(std::is_trivially_copyable<T>::value, "a block is copied byte by byte");
    static_assert(Size != 0 && (Size & (Size - 1)) == 0, "the indices wrap, so the size is a power of two");
    static_assert(std::atomic<std::uint32_t>::is_always_lock_free, "neither side may wait for a lock");

  public:
    /// The pushing thread only. Whether the value went in. Two loads, one copy and one store,
    /// or three loads and one store when it drops: nothing here depends on the popper.
    bool push(const T& value) noexcept {
        const std::uint32_t tail = m_tail.load(std::memory_order_relaxed);
        if (tail - m_head.load(std::memory_order_acquire) == Size) {
            m_dropped.store(m_dropped.load(std::memory_order_relaxed) + 1, std::memory_order_relaxed);
            return false;
        }
        m_ring[tail % Size] = value;
        m_tail.store(tail + 1, std::memory_order_release); // last: the popper never sees it half copied
        return true;
    }

    /// The popping thread only. Whether there was a value.
    bool pop(T& value) noexcept {
        const std::uint32_t head = m_head.load(std::memory_order_relaxed);
        if (head == m_tail.load(std::memory_order_acquire)) {
            return false;
        }
        value = m_ring[head % Size];
        m_head.store(head + 1, std::memory_order_release);
        return true;
    }

    /// The values dropped since reset. Any thread.
    std::uint32_t dropped() const noexcept {
        return m_dropped.load(std::memory_order_relaxed);
    }

    /// Empty again. Not beside any other call.
    void reset() noexcept {
        m_head.store(0, std::memory_order_relaxed);
        m_tail.store(0, std::memory_order_relaxed);
        m_dropped.store(0, std::memory_order_relaxed);
    }

  private:
    std::array<T, Size> m_ring{};
    std::atomic<std::uint32_t> m_head{0};    // written by the popper
    std::atomic<std::uint32_t> m_tail{0};    // written by the pusher
    std::atomic<std::uint32_t> m_dropped{0}; // written by the pusher
};

} // namespace monitor

#endif

Fix RingBuffer::push in /app/src/util/ringbuffer.rs. For positive capacities, a full buffer
must discard the oldest item and keep the new item. Preserve FIFO order, the public API
and existing tests. Format the entire workspace after your final changes.

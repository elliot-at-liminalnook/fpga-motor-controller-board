// Host stand-in for mjlib's TelemetryManager: accepts registrations, does nothing.
#pragma once
namespace mjlib { namespace micro {
class TelemetryManager {
 public:
  template <typename... A> explicit TelemetryManager(A...) {}
  template <typename T> void Register(const char*, T*) {}
};
}}

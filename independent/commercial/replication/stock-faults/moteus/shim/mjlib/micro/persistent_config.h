// Host stand-in for mjlib's PersistentConfig (Apache-2.0 project, own code).
// Needed only because the vendor file wants Boost. It stores the update
// callbacks and calls them on Load(); it reads and writes no configuration.
#pragma once
#include <functional>
#include <vector>
namespace mjlib { namespace micro {
class PersistentConfig {
 public:
  template <typename T, typename F> void Register(const char*, T*, F f) { f_.push_back(f); }
  void Load() { for (auto& f : f_) { f(); } }
 private:
  std::vector<std::function<void()>> f_;
};
}}

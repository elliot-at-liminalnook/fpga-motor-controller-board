// Host stand-in for the vendor test fixture of the same name (which wants Boost.Test).
#pragma once
#include "mjlib/micro/persistent_config.h"
#include "mjlib/micro/telemetry_manager.h"
namespace mjlib { namespace micro { namespace test {
struct PersistentConfigFixture {
  int pool = 0, command_manager = 0, write_stream = 0; char output_buffer[8] = {};
  PersistentConfig persistent_config;
};
}}}
